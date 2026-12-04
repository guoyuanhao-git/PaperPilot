"""Offline Windows product integration. Synthetic data; never calls a model."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
from http.server import ThreadingHTTPServer
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tests')]

BROWSER = r'''
const {chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.PAPERPILOT_CHROME?{executablePath:process.env.PAPERPILOT_CHROME}:{})});
 const page=await browser.newPage({viewport:{width:1440,height:1000}});
 const errors=[],bad=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('response',r=>{if(r.url().startsWith(process.env.TEST_URL)&&r.status()>=400)bad.push([r.status(),r.url()])});
 await page.route('**/*',route=>route.request().url().startsWith(process.env.TEST_URL)?route.continue():route.abort());
 try {
  await page.goto(process.env.TEST_URL,{waitUntil:'networkidle'});
  await page.locator('#first-user').click();
  await page.locator('#new-username').fill('synthetic_browser');
  await page.locator('#create-user-form').evaluate(form=>form.requestSubmit());
  await page.locator('#upload').waitFor();
  await page.locator('#upload').setInputFiles(process.env.TEST_PDF);
  await page.waitForFunction(()=>new URL(location.href).searchParams.has('paper')||document.querySelector('#upload')===null);
  await page.locator('#analyze').waitFor();
  if(await page.locator('#generate-presentation,#manage-ppt-samples,#ppt-samples-dialog').count())throw Error('Removed PPT controls remain');
  await page.locator('#manage-style-samples').click();
  await page.locator('#style-samples-dialog').waitFor();
  await page.locator('#close-style-samples').click();
  console.log('READER_REPORT_AND_MATH_STYLE_OK');
  await page.goto(process.env.TEST_URL,{waitUntil:'networkidle'});
  for(const view of ['library','knowledge','discover','conferences','profile','settings']){
   await page.locator(`button[data-view="${view}"]`).click();
   await page.waitForTimeout(350);
   if(view==='conferences'){
    const cards=page.locator('#cards .card');await cards.first().waitFor();
    if(await cards.count()!==13||await cards.locator('.rating').count()!==26)throw Error('Missing parallel conference ratings');
    if(await cards.locator('.direction-tag').count()!==13)throw Error('Missing direction tags');
    for(const card of await cards.all()){
     if(await card.locator('.direction-tag').innerText()!==await card.getAttribute('data-group'))throw Error('Direction tag lost');
    }
    const icra=page.locator('#cards [data-series="icra"]');
    if((await icra.locator('.rating').allTextContents()).join('|')!=='CCF-B|TH-A')throw Error('ICRA classifications incorrect');
    const corl=page.locator('#cards [data-series="corl"]');
    if((await corl.locator('.rating').allTextContents()).join('|')!=='CCF-N|TH-N')throw Error('Unlisted classification incorrect');
    await icra.locator('.rating').last().click();
    const detail=page.locator('#details');await detail.waitFor();
    const text=await detail.innerText();
    if(!text.includes('2019-08-13')||!text.includes('2026 · 第七版')||!text.includes('第 11 页'))throw Error('Missing classification provenance');
    await detail.locator('.close').click();
    await icra.locator('[data-focus]').click();
    await page.locator('#spotlight [data-focus="icra"][aria-pressed="true"]').waitFor();
    if((await page.locator('#spotlight .rating').allTextContents()).join('|')!=='CCF-B|TH-A')throw Error('Focused classifications missing');
    await page.screenshot({path:process.env.TEST_CONFERENCE_SCREENSHOT||process.env.TEST_SCREENSHOT+'.conferences.png',fullPage:true});
    await page.locator('#about').click();
    if(!(await page.locator('#ranking-sources').innerText()).includes('TH-CPL'))throw Error('Missing directory sources');
    await page.locator('#about-dialog .close').click();
    console.log('CONFERENCE_PARALLEL_RATINGS_AND_FOCUS_OK');
   }
   console.log('VIEW_OK',view);
  }
  await page.screenshot({path:process.env.TEST_SCREENSHOT,fullPage:true});
  if(errors.length||bad.length)throw Error(JSON.stringify({errors,bad}));
  console.log('BROWSER_UPLOAD_NAVIGATION_ASSETS_OK');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
'''


STORAGE_BROWSER = r"""
const {chromium}=require('playwright');
(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.PAPERPILOT_CHROME?{executablePath:process.env.PAPERPILOT_CHROME}:{})});
 const page=await browser.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:process.env.TEST_ANNOTATION_SCREENSHOT?3:1});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.route('**/*',r=>r.request().url().startsWith(process.env.TEST_URL)?r.continue():r.abort());
 try{
  // Keep the OS clipboard untouched while checking the exact Markdown sent to it.
  await page.addInitScript(()=>Object.defineProperty(navigator,'clipboard',{value:{
   writeText:async value=>{window.copiedFormula=value}
  }}));
  async function copyFormula(button,expected){
   await page.evaluate(()=>{window.copiedFormula=null});
   await button.focus();await button.press('Enter');
   await page.waitForFunction(value=>window.copiedFormula===value,expected);
   return expected;
  }
  await page.goto(process.env.TEST_URL,{waitUntil:'networkidle'});
  await page.locator('[data-paper]').first().click();
  for(const selector of ['.pagehead h1','.shared-paper-header .abstract-box','.shared-paper-header .source-caption']){
   if(await page.locator(selector+' .katex msub').count()!==1)throw Error('Missing typeset subscript in '+selector);
  }
  if(await page.locator('[data-reader-tab]').count()!==2)throw Error('Missing peer reading tabs');
  if(await page.locator('.shared-paper-header .source-caption').count()!==1)throw Error('Original abstract outside shared header');
  const blockSource='$$\n'+String.raw`\frac{a}{b}`+'\n$$';
  await copyFormula(page.locator('#reader-content-report .equation .formula-block').first(),blockSource);
  await page.locator('[data-reader-tab="translation"]').click();
  if(!await page.locator('#reader-content-translation').isVisible()||await page.locator('#reader-content-report').isVisible())throw Error('Reading contents stacked');
  if(await page.locator('.body-translation.panel, details.body-translation').count())throw Error('Translation still nested in a card');
  const marksToggle=page.getByRole('button',{name:'AI 标注',exact:true});
  const prose=page.locator('[data-translation-prose]').first();
  await copyFormula(prose.locator('.formula-copy').first(),'$x_i$');
  const originalText=await prose.textContent();
  if(await page.locator('[data-backfill-marks="translation"]').count())throw Error('Latest translation offered an unnecessary backfill');
  const motivationMark=prose.locator('.mark-motivation');
  if(await motivationMark.getAttribute('data-label')!=='动机')throw Error('Missing motivation label');
  const claimMark=prose.locator('.mark-claim').first();
  if(await marksToggle.getAttribute('aria-pressed')!=='true'||!await claimMark.isVisible())throw Error('Precomputed annotations missing');
  const bg=()=>claimMark.evaluate(m=>getComputedStyle(m).backgroundColor);
  const color=await bg();
  if(process.env.TEST_ANNOTATION_SCREENSHOT){
   const start=page.locator('.reader-content-tabs'),end=page.locator('[data-translation-prose]').last();
   await start.scrollIntoViewIfNeeded();
   const top=await start.boundingBox(),bottom=await end.boundingBox();
   const scroll=await page.evaluate(()=>window.scrollY);
   await page.screenshot({path:process.env.TEST_ANNOTATION_SCREENSHOT,clip:{x:top.x-12,y:scroll+top.y-8,width:top.width+24,height:bottom.y+bottom.height-top.y+20}});
  }
  await marksToggle.click();
  if(await bg()===color||await prose.textContent()!==originalText)throw Error('Plain view changed content or retained ink');
  await page.locator('[data-reader-tab="report"]').click();
  const upgrade=page.locator('[data-backfill-marks="report"]');
  await upgrade.click();
  await upgrade.waitFor({state:'detached'});
  if(!await page.locator('#reader-content-report mark.mark-motivation').isVisible())throw Error('Legacy report did not show its new motivation');
  if(await marksToggle.count())throw Error('Report should not offer an annotation toggle');
  const reportMark=page.locator('#reader-content-report mark.mark-method').first();
  if(!await reportMark.isVisible()||await reportMark.evaluate(m=>getComputedStyle(m).backgroundColor)==='rgba(0, 0, 0, 0)')throw Error('Translation preference hid a report annotation');
  await page.locator('[data-reader-tab="translation"]').click();
  if(await marksToggle.getAttribute('aria-pressed')!=='false')throw Error('Translation preference lost on tab switch');
  await marksToggle.click();
  if(await bg()!==color||await prose.textContent()!==originalText)throw Error('Annotations did not return');
  console.log('TRANSLATION_ANNOTATION_TOGGLE_OK');
  async function checkFigureViewer(mode, keyboard=false){
   const preview=page.locator(`#reader-content-${mode} .figure-preview`).first();
   const image=preview.locator('img'),expand=preview.locator('.figure-expand');
   await image.scrollIntoViewIfNeeded();
   await image.evaluate(img=>img.decode());
   const y=await page.evaluate(()=>window.scrollY);
   if(keyboard){await expand.focus();await expand.press('Enter')}else await image.dblclick();
   const large=page.locator('#figure-viewer img');
   await large.waitFor();await large.evaluate(img=>img.decode());
   if(await large.getAttribute('src')!==await image.evaluate(img=>img.currentSrc))throw Error('Wrong figure snapshot');
   const fit=await large.boundingBox();
   await page.locator('#figure-viewer-zoom').click();
   if((await large.boundingBox()).width<=fit.width)throw Error('Detail zoom failed');
   await page.locator('#figure-viewer-zoom').click();
   if(Math.abs((await large.boundingBox()).width-fit.width)>1)throw Error('Fit size not restored');
   await page.keyboard.press('Escape');
   await page.locator('#figure-viewer').waitFor({state:'hidden'});
   if(Math.abs(await page.evaluate(()=>window.scrollY)-y)>3)throw Error('Preview lost reading position');
  }
  await checkFigureViewer('translation');
  await page.locator('[data-reader-tab="translation"]').press('ArrowLeft');
  if(!await page.locator('#reader-content-report').isVisible())throw Error('Keyboard tab switch failed');
  await checkFigureViewer('report',true);
  console.log('PEER_READING_TABS_AND_SHARED_ABSTRACT_OK');
  await page.evaluate(()=>window.scrollTo(0,document.body.scrollHeight));
  await page.locator('#floating-paper-figures').waitFor({state:'visible'});
  const readingY=await page.evaluate(()=>window.scrollY);
  await page.locator('#floating-paper-figures').click();
  await page.locator('[data-picker-crop]').first().click();
  await page.locator('#crop-dialog').waitFor();
  await page.locator('#cancel-crop').click();
  await page.locator('#paper-figures-dialog').waitFor({state:'visible'});
  const pickerId=await page.locator('[data-picker-crop]').first().getAttribute('data-picker-crop');
  await page.locator('[data-picker-crop]').first().click();
  await page.locator('#crop-caption').fill('列表连续编辑测试');
  await page.locator('#save-crop').click();
  await page.locator('#crop-dialog').waitFor({state:'hidden'});
  await page.locator('#paper-figures-dialog').waitFor({state:'visible'});
  if(!(await page.locator(`[data-picker-crop="${pickerId}"]`).innerText()).includes('列表连续编辑测试'))throw Error('Returned picker has stale caption');
  const pickerItems=page.locator('[data-picker-crop]');
  await pickerItems.nth(Math.min(1,await pickerItems.count()-1)).click();
  await page.locator('#crop-dialog').waitFor({state:'visible'});
  await page.locator('#cancel-crop').click();
  await page.locator('#close-paper-figures').click();
  console.log('SAVE_RETURNS_TO_UPDATED_FIGURE_PICKER_OK');
  if(Math.abs(await page.evaluate(()=>window.scrollY)-readingY)>3)throw Error('Figure picker moved reading position');
  await page.locator('#reader-content-report .figure-preview').first().hover();
  await page.locator('#reader-content-report .report-crop').first().click();
  await page.locator('#crop-dialog').waitFor();
  const directY=await page.evaluate(()=>window.scrollY);
  await page.locator('#crop-caption').fill('当前位置修改图注');
  await page.locator('#save-crop').click();
  await page.locator('#crop-dialog').waitFor({state:'hidden'});
  if(Math.abs(await page.evaluate(()=>window.scrollY)-directY)>3)throw Error('Direct figure save moved reading position');
  // Start at a paragraph with the page toolbar out of view.
  const paragraph=page.locator('#reader-content-report .report-section p:visible').last();
  await paragraph.evaluate(el=>el.scrollIntoView({block:'start'}));
  await page.locator('#floating-paper-notes').click();
  const editor=page.locator('.paper-notes #personal-notes');
  await editor.fill('这个观察值得在下一组实验中验证。');
  const column=page.locator('.reading-column');
  const offset=await column.evaluate(el=>el.scrollTop);
  if(offset<=0||await column.locator('#personal-notes').count())throw Error('Notes did not open beside the current passage');
  await page.locator('#open-paper-chat').click();
  const chatFormula=await copyFormula(page.locator('#chatmessages .assistant .formula-copy').first(),'$x^2$');
  await page.locator('#question').fill('草稿问题');
  await page.locator('#open-paper-notes').click();
  if(await editor.inputValue()!=='这个观察值得在下一组实验中验证。'||Math.abs(await column.evaluate(el=>el.scrollTop)-offset)>3)throw Error('Switching panels lost notes or position');
  await page.locator('#close-paper-notes').click();
  await page.locator('#floating-paper-notes').click();
  const syntaxButton=page.getByRole('button',{name:'语法速查'});
  const syntaxTable=page.getByRole('table',{name:'Markdown 常用写法'});
  const beforeHelp=await editor.inputValue();
  if(await syntaxTable.isVisible())throw Error('Syntax guide should start collapsed');
  await syntaxButton.focus();
  await syntaxButton.press('Enter');
  if(await syntaxTable.locator('code').filter({hasText:'[[图 1]]'}).count()!==1)throw Error('Missing note figure syntax');
  if(await editor.inputValue()!==beforeHelp||!await editor.isEditable())throw Error('Syntax guide interrupted editing');
  const sourceText='## 我的判断\n\n**证据**来自 [[图 1]]。代码示例 `[[表 1]]`，缺失引用 [[表 999]]。\n\n';
  await editor.fill(sourceText+chatFormula+'\n\n'+blockSource+'\n\n');
  await editor.evaluate(el=>el.setSelectionRange(el.value.length,el.value.length));
  await page.locator('#insert-note-figure').selectOption({index:1});
  const markdownNotes=await editor.inputValue();
  if(!markdownNotes.startsWith(sourceText)||!markdownNotes.includes('#fig-'))throw Error('Figure was not inserted at the caret');
  await page.locator('#toggle-notes-preview').click();
  if(await syntaxButton.isVisible()||await syntaxTable.isVisible())throw Error('Syntax guide shown in preview');
  const notePreview=page.locator('#notes-preview');
  if(await notePreview.locator('h3').innerText()!=='我的判断'||await notePreview.locator('strong').innerText()!=='证据'||await notePreview.locator('code').innerText()!=='[[表 1]]')throw Error('Incorrect Markdown preview');
  if(await notePreview.locator('.katex msup').count()!==1||await notePreview.locator('.katex-display mfrac').count()!==1)throw Error('Copied formulas did not render in notes');
  console.log('COPY_LATEX_FROM_REPORT_TRANSLATION_AND_CHAT_OK');
  const refs=notePreview.locator('.note-figure img');
  if(await refs.count()!==2||await notePreview.locator('.note-figure-missing').count()!==1)throw Error('Figure references not resolved correctly');
  for(const image of await refs.all())await image.evaluate(img=>img.decode());
  const reportImage=page.locator('#reader-content-report .figure-preview img').first();
  if(!(await refs.last().evaluate(img=>new URL(img.src).searchParams.get('view')==='notes'))||
     await refs.last().evaluate(img=>img.naturalWidth)!==await reportImage.evaluate(img=>img.naturalWidth))
   throw Error('Note embed did not use reading-quality pixels');
  if(await page.locator('#figure-viewer').isVisible())throw Error('Embedding opened a dialog');
  await refs.last().dblclick();
  await page.locator('#figure-viewer img').evaluate(img=>img.decode());
  await page.keyboard.press('Escape');
  if(Math.abs(await column.evaluate(el=>el.scrollTop)-offset)>3)throw Error('Reading position lost while viewing a cited figure');
  const savedNotes=page.waitForResponse(r=>r.url().endsWith('/api/paper-update')&&r.request().postDataJSON()?.notes);
  await page.locator('#save-notes').click();
  if((await (await savedNotes).json()).notes!==await editor.inputValue())throw Error('Side notes were not persisted');
  await page.locator('#open-paper-chat').click();
  if(await page.locator('#question').inputValue()!=='草稿问题')throw Error('Switching panels lost the question draft');
  console.log('SIDE_NOTES_READING_POSITION_DRAFT_AND_SAVE_OK');
  await page.locator('#open-paper-figures').click();
  await page.locator('#paper-figures-dialog').waitFor();
  await page.locator('#close-paper-figures').click();
  await page.locator('#close-paper-chat').click();
  console.log('IN_PLACE_FIGURE_PICKER_DIRECT_EDIT_AND_CHAT_LAYOUT_OK');
  await page.setViewportSize({width:390,height:844});
  await page.locator('#open-paper-notes').click();
  await page.locator('#toggle-notes-preview').click();
  if(!await syntaxTable.isVisible()||(await editor.boundingBox()).height<50)throw Error('Narrow editor cannot be used beside the syntax guide');
  await syntaxButton.click();
  if(await syntaxTable.isVisible())throw Error('Syntax guide did not close');
  const reportBox=await column.boundingBox(),notesBox=await editor.boundingBox();
  if(notesBox.y<reportBox.y+reportBox.height-1||notesBox.width<240||notesBox.height<70||notesBox.x+notesBox.width>390)throw Error('Narrow layout must keep the report and note editor visible');
  if(await editor.inputValue()!==markdownNotes)throw Error('Reopened notes missing');
  await page.locator('#close-paper-notes').click();
  await page.setViewportSize({width:1440,height:1000});
  const marker=page.locator('#ai-recommended'),details=page.locator('#reading-focus-details');
  const summary=details.locator('summary'),category=details.locator('#reading-category');
  const expanded=()=>details.evaluate(el=>el.open);
  async function mark(checked){
   const response=page.waitForResponse(r=>r.url().endsWith('/api/paper-update')&&r.request().postDataJSON()?.ai_recommended===checked);
   await marker.setChecked(checked);
   if((await (await response).json()).ai_recommended!==checked)throw Error('AI recommendation flag not saved');
   await page.waitForFunction(()=>!document.querySelector('#ai-recommended').disabled);
  }
  if(await page.locator('#reading-reason').count()||await marker.isChecked()||await expanded())throw Error('Unexpected initial recommendation state');
  const summaryBox=await summary.boundingBox();
  await page.mouse.click(summaryBox.x+16,summaryBox.y+summaryBox.height/2);
  if(await expanded())throw Error('Unmarked paper expanded');
  await mark(true);
  if(await expanded())throw Error('Checking recommendation opened the panel');
  await summary.click();
  if(await category.inputValue()!=='')throw Error('Unexpected default classification');
  const categorySave=page.waitForResponse(r=>r.url().endsWith('/api/paper-update'));
  await category.selectOption('必读');
  if((await (await categorySave).json()).reading_category!=='必读')throw Error('Paper category not persisted');
  const points=page.locator('#reading-focus .focus-point'),questions=points.locator('textarea');
  if(await points.count()!==2||await questions.nth(0).inputValue()!=='已有问题')throw Error('Old numbered notes not restored');
  await points.nth(0).locator('input').check();
  await page.locator('#add-reading-focus').click();
  await questions.nth(2).fill('核对比较条件');
  await questions.nth(2).press('End');await questions.nth(2).press('Enter');
  const longQuestion='在不同的实验条件下，对照组是否仍然可比？'.repeat(6);
  await questions.nth(3).fill(longQuestion);
  if(await questions.nth(3).evaluate(el=>el.clientHeight<60||el.scrollHeight>el.clientHeight+1))throw Error('Long question does not fit');
  await points.nth(1).hover();await points.nth(1).locator('.focus-remove').click();
  if(await points.count()!==3||await points.nth(1).locator('.focus-number').innerText()!=='2.')throw Error('Removal did not renumber questions');
  const clueSave=page.waitForResponse(r=>r.url().endsWith('/api/paper-update'));
  await page.locator('#save-reading-clue').click();
  const stored=await (await clueSave).json();
  if(stored.reading_category!=='必读'||stored.reading_focus_items.length!==3||!stored.reading_focus_items[0].done||stored.reading_focus_items[1].text!=='核对比较条件'||stored.reading_focus_items[2].done)throw Error('Reading clue not saved');
  await page.reload({waitUntil:'networkidle'});
  if(!await marker.isChecked()||await expanded())throw Error('Reopening paper should show checked, collapsed recommendation');
  await summary.focus();await summary.press('Enter');
  await mark(false);
  if(await expanded()||await category.isVisible())throw Error('Unmarked panel still open');
  await mark(true);
  if(await expanded())throw Error('Rechecking expanded panel');
  await summary.click();
  if(await category.inputValue()!=='必读')throw Error('Unchecking deleted classification');
  if(!await points.nth(0).locator('input').isChecked()||await questions.nth(2).inputValue()!==longQuestion)throw Error('Saved reading checklist lost');
  console.log('READING_FOCUS_MIGRATE_EDIT_WRAP_CHECK_REOPEN_OK');
  await page.locator('#open-paper-figures').click();
  await page.locator('#picker-scope').selectOption('selected');
  await page.locator('[data-figure]').first().waitFor();
  const box=page.locator('[data-figure]').first();
  const toggle=page.waitForResponse(r=>r.url().endsWith('/api/paper-update'));
  await box.uncheck();
  if(!(await (await toggle).json()).figures.some(f=>!f.selected))throw Error('Picker selection not saved');
  await page.locator('#picker-add-figure').click();
  await page.locator('#crop-caption').fill('新添加的示例图');
  await page.locator('#save-crop').click();
  await page.locator('#paper-figures-dialog').waitFor({state:'visible'});
  const added=page.locator('.picker-row').filter({hasText:'新添加的示例图'});
  await added.locator('[data-remove-figure]').click();
  await page.locator('#confirm-remove-figure').click();
  await added.waitFor({state:'detached'});
  const initialFigures=await page.locator('[data-remove-figure]').count();
  await page.locator('#close-paper-figures').click();
  if(!initialFigures)throw Error('Missing removal control');
  const figureId=await page.locator('#reader-content-report [data-crop]').first().getAttribute('data-crop');
  const cropButton=page.locator(`#reader-content-report [data-crop="${figureId}"]`).first();
  async function saveCaption(expected,kind){
   const response=page.waitForResponse(r=>r.url().endsWith('/api/paper-update')&&r.request().method()==='POST');
   await page.locator('#save-crop').click();
   const saved=await (await response).json();
   const figure=saved.figures.find(f=>f.id===figureId),reported=saved.report.figures.find(f=>f.id===figureId);
   if(!figure||figure.caption!==expected||figure.kind!==kind||reported?.caption!==expected||saved.translation.figures.find(f=>f.id===figureId)?.caption!==expected||saved.translation.figures.find(f=>f.id===figureId)?.caption_zh!==figure.caption_zh)throw Error('Caption identity not synchronized');
   if(saved.figures.length!==initialFigures)throw Error('Caption correction created another figure');
   await page.waitForFunction(()=>!document.querySelector('#save-crop').disabled);
   await page.locator('#crop-dialog').waitFor({state:'hidden'});
   return figure;
  }
  await cropButton.locator("xpath=ancestor::figure").hover();await cropButton.click();await page.locator('#crop-mode-text').click();
  if(!(await page.locator('#crop-source-caption').inputValue()))throw Error('Existing source caption not prefilled');
  await page.route('**/api/crop-caption-translate',async route=>{
   const body=route.request().postDataJSON();
   if(body.text!=='Figure 2: Manually corrected caption')throw Error('Manual caption not sent');
   await route.fulfill({json:{original:body.text,translation:'Figure 2: 手动原文的模拟译文'}});
  });
  await page.locator('#crop-source-caption').fill('Figure 2: Manually corrected caption');
  await page.locator('#translate-crop-caption').click();
  await page.waitForFunction(()=>document.querySelector('#crop-caption').value==='Figure 2: 手动原文的模拟译文');
  await page.unroute('**/api/crop-caption-translate');
  console.log('MANUAL_CAPTION_TRANSLATION_UI_MOCK_OK');
  await page.locator('#crop-source-caption').fill('figure 10: Corrected caption.');
  await page.locator('#crop-caption').fill('手动填写的中文图注');
  let corrected=await saveCaption('figure 10: Corrected caption.','figure');
  if(corrected.caption_zh!=='手动填写的中文图注')throw Error('Manual Chinese lost');
  await cropButton.locator("xpath=ancestor::figure").hover();await cropButton.click();await page.locator('#crop-mode-text').click();
  // Select actual PDF text to correct the now-wrong Figure 10 without translating.
  const captionLine=page.locator('#crop-text-layer span').filter({hasText:'Figure 1.'}).first();
  await captionLine.waitFor();
  const original=await captionLine.evaluate(el=>{
   const range=document.createRange();range.selectNodeContents(el);
   const selection=window.getSelection();selection.removeAllRanges();selection.addRange(range);
   el.dispatchEvent(new MouseEvent('mouseup',{bubbles:true}));return el.textContent.trim();
  });
  if(!(await page.locator('#crop-caption-status').innerText()).includes('Figure 1'))throw Error('Selected label not detected');
  corrected=await saveCaption(original,'figure');
  if(corrected.caption_zh)throw Error('Old translation retained after changing source');
  await cropButton.locator("xpath=ancestor::figure").hover();await cropButton.click();await page.locator('#crop-mode-text').click();
  await page.locator('#crop-caption').fill('用户新输入的表注');
  await page.locator('#crop-source-caption').fill('Table 4 Corrected table caption');
  corrected=await saveCaption('Table 4 Corrected table caption','table');
  if(corrected.caption_zh!=='用户新输入的表注')throw Error('New manual Chinese overwritten');
  await cropButton.locator("xpath=ancestor::figure").hover();await cropButton.click();await page.locator('#crop-mode-text').click();
  await page.locator('#crop-source-caption').fill('Figure 99: Cancel this edit.');
  await page.locator('#cancel-crop').click();
  if(!(await cropButton.locator('xpath=ancestor::figure').innerText()).includes('Table 4'))throw Error('Cancel changed saved label');
  console.log('CAPTION_SELECTION_RENUMBERS_WITHOUT_TRANSLATION_AND_PRESERVES_ID_OK');
  await page.locator('#open-paper-notes').click();
  await page.locator('#toggle-notes-preview').click();
  if(await notePreview.locator('.note-figure').last().getAttribute('aria-label')!=='表 4')throw Error('Inserted reference did not follow renumbering');
  await page.locator('#close-paper-notes').click();
  console.log('MARKDOWN_NOTES_RENDER_REFERENCE_AND_RENUMBER_OK');
  await page.locator('#open-paper-figures').click();
  await page.locator('[data-remove-figure]').first().click();
  await page.locator('#cancel-storage-operation').click();
  if(await page.locator('[data-remove-figure]').count()!==initialFigures)throw Error('Cancel removed candidate');
  await page.locator('[data-remove-figure]').first().click();
  await page.locator('#confirm-remove-figure').click();
  await page.locator('#paper-storage-dialog').waitFor({state:'hidden'});
  if(await page.locator('[data-remove-figure]').count()!==initialFigures-1)throw Error('Candidate remained');
  if(!await page.locator('[data-export="pdf"]').count())throw Error('Candidate removal lost report');
  await page.locator('#close-paper-figures').click();
  console.log('FIGURE_REMOVAL_CANCEL_AND_REPORT_PRESERVATION_OK');
  await page.locator('.paper-more summary').click();
  await page.locator('[data-delete-report]').click();
  await page.locator('#cancel-storage-operation').click();
  if(!await page.locator('[data-export="pdf"]').count())throw Error('Cancel removed report');
  await page.locator('#back').click();
  await page.locator('#batch-storage').click();
  await page.locator('[data-batch-operation="report"]').click();
  await page.locator('#batch-storage-all').check();
  await page.locator('[data-batch-operation="pdf"]').click();
  if(!await page.locator('#preview-batch-storage').isDisabled())throw Error('Operation switch kept selection');
  await page.locator('[data-batch-operation="report"]').click();
  await page.locator('#batch-storage-all').check();
  await page.locator('#preview-batch-storage').click();
  await page.locator('#cancel-storage-operation').click();
  await page.locator('#batch-storage').click();
  await page.locator('[data-batch-operation="report"]').click();
  await page.locator('#batch-storage-all').check();
  await page.locator('#preview-batch-storage').click();
  await page.locator('#confirm-batch-storage').click();
  await page.locator('#done-batch-storage').click();
  await page.locator('[data-paper]').first().click();
  if(await page.locator('[data-export="pdf"]').count())throw Error('Report not removed');
  if(await page.locator('p').filter({hasText:'用于验证共享摘要仅显示一次。'}).count()!==1)throw Error('Shared abstract duplicated or missing');
  if(await page.getByText('先看懂这篇论文在解决什么',{exact:true}).count())throw Error('Empty report prompt shown over translation');
  if(await page.locator('[data-reader-tab]').count()!==1||!await page.locator('#reader-content-translation').isVisible())throw Error('Single translation tab not selected');
  const translatedImage=page.locator('.body-translation img').first();
  await translatedImage.waitFor();
  await translatedImage.evaluate(img=>img.decode());
  if(!(await page.locator('.body-translation figcaption').first().innerText()).includes('用户新输入的表注'))throw Error('Updated caption not retained');
  if(await page.locator('.body-translation .source-caption, .body-translation .error, .body-translation .hint').count())throw Error('Redundant translation hints visible');
  console.log('TRANSLATION_IMAGES_AND_CAPTIONS_AFTER_REPORT_DELETE_OK');

  await page.locator('#analyze').waitFor();
  await page.locator('#back').click();
  await page.locator('#batch-storage').click();
  await page.locator('[data-batch-storage]').first().check();
  await page.locator('#preview-batch-storage').click();
  await page.locator('#confirm-batch-storage').waitFor();
  await page.screenshot({path:process.env.TEST_STORAGE_SCREENSHOT,fullPage:true});
  await page.locator('#cancel-storage-operation').click();
  await page.locator('#batch-storage').click();
  await page.locator('#batch-storage-all').check();
  await page.locator('#preview-batch-storage').click();
  await page.locator('#confirm-batch-storage').click();
  await page.locator('#done-batch-storage').click();
  await page.locator('[data-paper]').first().click();
  await page.getByText('原文已释放',{exact:true}).waitFor();
  await checkFigureViewer('translation');
  await page.locator('#open-paper-notes').click();
  const retained=notePreview.locator('.note-figure img').last();
  await retained.evaluate(img=>img.decode());
  if(!new URL(await retained.getAttribute('src'),page.url()).searchParams.has('translation'))throw Error('Released paper note failed to use the translation snapshot');
  console.log('FIGURE_VIEWER_REPORT_TRANSLATION_RELEASE_SCROLL_AND_ZOOM_OK');
  if(errors.length)throw Error(JSON.stringify(errors));
  console.log('REPORT_DELETE_CANCEL_AND_BATCH_RELEASE_OK');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
"""


def main():
    if not sys.flags.utf8_mode:
        raise SystemExit('Run with python -X utf8 tests/verify_windows_product.py')
    with tempfile.TemporaryDirectory(prefix='paperpilot-product-') as tmp:
        os.environ['PAPERPILOT_DATA'] = str(Path(tmp) / '测试 data')
        from paperpilot import accounts, documents, exports, providers, store
        from paperpilot.server import Handler
        from test_core import pdf, report
        accounts.initialize()
        fixture = Path(tmp) / '合成 paper.pdf'
        fixture.write_bytes(pdf())
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with patch.object(providers, 'generate', side_effect=AssertionError('Unexpected real model call')):
                result = subprocess.run(['node', '-e', BROWSER], cwd=ROOT, env={**os.environ, 'TEST_URL':f'http://127.0.0.1:{server.server_port}', 'TEST_PDF':str(fixture), 'TEST_SCREENSHOT':str(Path(tmp)/'browser.png')}, capture_output=True, text=True, timeout=100)
                print(result.stdout, flush=True)
                if result.returncode:
                    raise RuntimeError(result.stderr)
                with store.scope(accounts.binding(accounts.entry())):
                    papers = store.all_objects('paper')
                    assert len(papers) == 1, papers
                    paper = papers[0]
                    assert paper['page_count'] == 2
                    paper.update(paper_type='research', report={**report(paper), 'mode':'detailed', 'figures':paper['figures']})
                    paper['report']['sections'][0]['paragraphs']=['静止场景也在重复计算相同动作。']
                    paper['report']['sections'][1]['annotations']=[{'quote':'Sample paragraph.', 'kind':'method', 'focus':False}]
                    paper['report']['sections'][1]['equations']=[{'latex':r'\frac{a}{b}','meaning':'比值','implementation':''}]
                    paper['messages']=[{'role':'assistant','content':r'参考 \(x^2\)。','model':'fixture','provider':'codex'}]
                    paper['reading_focus']='1.已有问题\n2.第二个问题'
                    paper['original_title']='π_{0.5}: Synthetic Title'
                    paper['abstract_record']={'original':r'Synthetic $\pi_{0}$ abstract.', 'translation':'用于验证共享摘要仅显示一次。pi_{0}'}
                    paper['translation']={'generated_at':'2026-11-21T00:00:00+00:00',
                        'extraction_note':'合成译文，仅用于验证界面。',
                        'annotations':{'version':3,'sections':[
                            [{'quote':'场景静止时仍反复计算相同动作','kind':'motivation','focus':False},
                             {'quote':'规划频率可以随场景变化调整','kind':'claim','focus':False},
                             {'quote':'比较相邻两帧的观测差异','kind':'method','focus':False}],
                            [{'quote':'重复规划的次数减少','kind':'evidence','focus':False},
                             {'quote':'物体突然移动时，沿用旧动作可能错过纠正时机','kind':'limit','focus':True}]]},
                        'sections':[{'page':1,'translation':'## 动作复用与反馈控制\n机器人通常按固定频率重新规划，场景静止时仍反复计算相同动作。\n\n本文提出，规划频率可以随场景变化调整。\n\n控制器比较相邻两帧的观测差异，再决定继续执行当前动作，还是重新计算。记为 $x_i$。'},
                            {'page':2,'translation':'在静态场景的对照实验中，重复规划的次数减少，任务完成率保持稳定。\n\n物体突然移动时，沿用旧动作可能错过纠正时机。这个条件决定了何时需要重新观测。','figures':[f['id'] for f in paper['figures']]}],
                        'figures':[{**f,'caption_zh':'Figure 1. 合成测试图注'} for f in paper['figures']]}
                    store.save('paper', paper)
                    info=exports.export(paper['id'],'pdf',print)
                    from pypdf import PdfReader
                    path=documents.directory(paper['id'])/'exports'/info['filename']
                    assert len(PdfReader(path).pages)>0
                    print('REAL_PDF_EXPORT_OK',flush=True)
                def upgrade_motivation(config, system, messages, **kwargs):
                    assert '本次只补充' in system
                    assert '1. 静止场景也在重复计算相同动作。' in messages[0]['content']
                    return {'value': {'selected': [{'id': 1, 'kind': 'motivation', 'focus': False}]},
                            'usage': {}, 'provider': 'fixture', 'model': 'fixture'}
                with patch.object(providers, 'generate', side_effect=upgrade_motivation) as marks_model:
                    result = subprocess.run(['node', '-e', STORAGE_BROWSER], cwd=ROOT, env={**os.environ, 'TEST_URL':f'http://127.0.0.1:{server.server_port}', 'TEST_STORAGE_SCREENSHOT':os.environ.get('TEST_STORAGE_SCREENSHOT', str(Path(tmp)/'storage-preview.png'))}, capture_output=True, text=True, timeout=100)
                    assert marks_model.call_count == 1, 'Only the explicit legacy upgrade may call a model'

                print(result.stdout, flush=True)
                if result.returncode:
                    raise RuntimeError(result.stderr)
                with store.scope(accounts.binding(accounts.entry())):
                    saved = store.all_objects('paper')[0]
                    assert saved['report'] is None and saved['pdf_released']
                    assert path.exists(), 'Existing exported PDF must remain'

        finally:
            server.shutdown();server.server_close();thread.join(timeout=5)
    print('WINDOWS_PRODUCT_INTEGRATION_PASSED',flush=True)


if __name__ == '__main__':
    main()
