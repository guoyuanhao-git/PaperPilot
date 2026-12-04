/* Public discovery content in, personal reading choices stay in PaperPilot. */
let paperFeed='embodied',embodiedMode='daily',embodiedDays=7,
    embodiedLoading=false,embodiedError='',embodiedDate='',embodiedRequest=0;
const embodiedResults=new Map();
function embodiedToday(){return new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Shanghai',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date())}
function embodiedCard(p,runId,ranked=false){
 const ref=cardRefs.push({paper:p,origin:'embodied-daily',runId})-1;
 const saved=(state.favorites||[]).find(f=>f.paper.paper_url===p.paper_url);
 return `<article class="rec-card embodied-paper" data-view-anchor="embodied-${esc(p.id)}">${ranked?`<div class="embodied-rank"><span aria-label="第 ${esc(p.rank)} 名">#${esc(p.rank)}</span><span>arXiv:${esc(p.id)}</span><span title="Hugging Face 累计点赞">${esc(p.likes)} 个 HF 赞</span></div>`:''}<h3><a href="${esc(p.reading_url)}" target="_blank" rel="noopener noreferrer">${ReportView.metadataInline(p.title)} ↗</a></h3>${p.summary?`<details class="embodied-summary"><summary>一句话概括${p.reading_ready?'':' · 摘要预览'}</summary><p>${ReportView.metadataInline(p.summary)}</p></details>`:''}<div class="row card-actions"><button class="secondary" data-save-card="${ref}" ${saved?'disabled':''}>${saved?'已加入待读清单':'加入待读清单'}</button><button class="textbtn" data-import="${esc(p.paper_url)}" ${saved?`data-import-favorite="${esc(saved.id)}"`:''} data-task>导入阅读</button>${hotspotSkipButton(p,'embodied-daily',runId)}</div></article>`;
}
function embodiedPanel(){
 const popular=embodiedMode==='popular',day=embodiedDate||embodiedToday();
 const result=embodiedResults.get(popular?embodiedDays:'daily');
 const current=popular||result?.day===day?result:null;
 const items=(current?.items||[]).filter(p=>!hotspotIsSkipped(p));
 const home=new URL(state.embodied_daily?.home||'https://ipplab.github.io/embodied-ai-daily-papers/?lang=zh');
 if(popular){home.searchParams.set('view','popular');home.searchParams.set('days',String(embodiedDays))}
 const error=embodiedError||current?.error;
 const daily=state.embodied_daily;
 const invitation=items.length && daily?.repository && !daily.star_invite_dismissed
  ? `<footer class="embodied-star-invite"><span>喜欢具身日报？</span><a id="embodied-star-link" href="${esc(daily.repository)}" target="_blank" rel="noopener noreferrer"><span aria-hidden="true">☆</span> 去 GitHub 点个 Star ↗</a><button type="button" id="dismiss-embodied-star" class="textbtn">不再显示</button></footer>` : '';
 return `<section class="panel"><div class="section-head"><h2 class="hotspot-section-title"><a href="${esc(home.href)}" target="_blank" rel="noopener noreferrer">具身日报 ↗</a></h2></div>
 <div class="embodied-toolbar"><div class="embodied-modes" role="group" aria-label="具身日报栏目">${[['daily','每日论文'],['popular','热门论文']].map(([mode,label])=>`<button type="button" data-embodied-mode="${mode}" aria-pressed="${embodiedMode===mode}">${label}</button>`).join('')}</div>
 <div class="row">${popular?`<select id="embodied-period" aria-label="热门论文时段">${[7,30].map(n=>`<option value="${n}" ${n===embodiedDays?'selected':''}>近 ${n} 天</option>`).join('')}</select>`:`<input id="embodied-date" type="date" aria-label="日报日期" value="${esc(day)}" max="${embodiedToday()}">`}<button id="embodied-refresh" class="textbtn" ${embodiedLoading?'disabled':''}>${embodiedLoading?'读取中…':'刷新'}</button></div></div>
 ${error?`<p class="error" role="status">${esc(error)}</p>`:''}<div class="daily-list" data-scroll-key="embodied-${popular?'popular-'+embodiedDays:esc(day)}">${items.map(p=>embodiedCard(p,current.id,popular)).join('')||(!error?`<p class="muted">${embodiedLoading?'正在读取…':popular?'该时段暂无待浏览的热门论文。':'当天暂无待浏览论文。'}</p>`:'')}${invitation}</div></section>`;
}
async function refreshEmbodied(){
 const seq=++embodiedRequest,popular=embodiedMode==='popular',days=embodiedDays;
 const query=popular?{days}:{date:embodiedDate||embodiedToday()};
 embodiedLoading=true;embodiedError='';
 if(view==='hotspots'&&paperFeed==='embodied')render();
 try{
  const result=await request('/api/embodied-daily?'+new URLSearchParams(query));
  if(popular&&result.days!==days)throw Error('请在后台任务结束后重启 PaperPilot，以加载热门榜单。');
  if(seq===embodiedRequest)embodiedResults.set(popular?days:'daily',result);
 }
 catch(e){if(seq===embodiedRequest)embodiedError=e.message}
 finally{if(seq===embodiedRequest){embodiedLoading=false;if(view==='hotspots'&&paperFeed==='embodied')render()}}
}
function enterHotspots(){
 if(paperFeed==='embodied')void refreshEmbodied();
}
function bindEmbodied(){
 if($('#paper-feed'))$('#paper-feed').onchange=e=>{paperFeed=e.target.value;render();enterHotspots()};
 document.querySelectorAll('[data-embodied-mode]').forEach(button=>button.onclick=()=>{
  if(embodiedMode===button.dataset.embodiedMode)return;
  embodiedMode=button.dataset.embodiedMode;void refreshEmbodied();
 });
 if($('#embodied-period'))$('#embodied-period').onchange=e=>{embodiedDays=Number(e.target.value);void refreshEmbodied()};
 if($('#embodied-date'))$('#embodied-date').onchange=e=>{embodiedDate=e.target.value||embodiedToday();void refreshEmbodied()};
 if($('#embodied-refresh'))$('#embodied-refresh').onclick=()=>void refreshEmbodied();
 const star=$('#embodied-star-link');
 if(star){
  const dismiss=()=>guard(async()=>{
   await request('/api/embodied-daily/dismiss-star-invite',{});
   state.embodied_daily.star_invite_dismissed=true;
   document.querySelector('.embodied-star-invite')?.remove();
  });
  star.onclick=dismiss;
  star.onauxclick=e=>{if(e.button===1)void dismiss()};
  $('#dismiss-embodied-star').onclick=dismiss;
 }
}
async function openDailyHandoff(){
 const params=new URLSearchParams(location.search),id=params.get('daily-paper');
 if(!id)return;
 // Navigation only previews; writing always requires an explicit local click.
 if(state.accounts?.enabled&&!state.accounts.active)return;
 try{
  const result=await request('/api/embodied-paper?'+new URLSearchParams({id}));
  const p=result.items[0];
  const dialog=document.createElement('dialog');dialog.className='daily-handoff';
  dialog.innerHTML=`<div class="section-head"><h2>加入待读清单</h2><button class="textbtn" data-close>取消</button></div><h3>${ReportView.metadataInline(p.title)}</h3>${p.summary?`<p>${ReportView.metadataInline(p.summary)}</p>`:''}<p class="small muted">保存到 ${esc(state.accounts.users.find(u=>u.id===state.accounts.active)?.name||'当前用户')}</p><p class="error" role="status"></p><button class="primary" data-confirm>加入待读清单</button>`;
  document.body.append(dialog);dialog.onclose=()=>{dialog.remove();params.delete('daily-paper');history.replaceState(null,'',location.pathname+(params.size?'?'+params:'')+location.hash)};
  dialog.querySelector('[data-close]').onclick=()=>dialog.close();
  dialog.querySelector('[data-confirm]').onclick=async e=>{const b=e.currentTarget;b.disabled=true;try{await request('/api/favorite',{origin:'embodied-daily',run_id:result.id,paper_id:p.id});await reload(false);dialog.close();render();toast('已加入待读清单')}catch(err){dialog.querySelector('[role=status]').textContent=err.message;b.disabled=false}};
  dialog.showModal();
 }catch(e){toast(e.message,true)}
}
