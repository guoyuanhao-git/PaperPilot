/* Shared, escaped rendering for the reader and PDF exporter. No model HTML. */
(function(root){
 const escape=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 // A crop's normalized page width is a hint, not a claim about column layout.
 // Legacy translations may include an author's visiting-affiliation footnote.
 // Only omit a complete, explicitly marked administrative note, never technical notes.
 function translationText(value){
  return String(value||'').split(/\n\s*\n/).filter(paragraph=>{
   const text=paragraph.trim();
   if(!/^(?:\\?\*|[†‡])\s*/.test(text))return true;
   const body=text.replace(/^(?:\\?\*|[†‡])\s*/,'');
   return !/^(?:(?:本|部分|这项|此项)(?:工作|研究)|(?:工作|研究)的一部分)在[^。！？\n]{1,120}(?:访问|访学)[^。！？\n]{0,120}期间完成[。.]?$/.test(body)
       && !/^(?:(?:本|部分|这项|此项)(?:工作|研究)|(?:工作|研究)的一部分)在(?:访问|访学)[^。！？\n]{1,120}期间完成[。.]?$/.test(body);
  }).join('\n\n');
 }
 function figureWidth(figure){
  const box=figure?.bbox;
  if(!Array.isArray(box)||box.length!==4||box.some(v=>!Number.isFinite(v)||v<0||v>1)||box[2]<=box[0]||box[3]<=box[1])return 100;
  const table=/^(?:Table|表)\s*/i.test(figure.caption||figure.caption_zh||'')||figure.kind==='table';
  return Math.round(Math.min(100,Math.max(table?80:64,(box[2]-box[0])/0.84*100)));
 }
 const themes={motivation:['研究动机','#925313','#fff2df'],method:['核心方法','#225f8b','#eaf3fb'],experiments:['实验证据','#28715b','#e9f4ed'],conclusion:['研究结论','#71508e','#f3ecf8'],relevance:['研究联系','#71508e','#f3ecf8']};
 function theme(section){return section.key==='conclusion'?themes.conclusion:section.textbook?['教材式精读','#225f8b','#eaf3fb']:themes[section.focus||section.key]||['阅读重点','#225f8b','#eaf3fb']}
 function chunks(text,max=180){
  const result=[];let current='';
  for(const sentence of String(text).match(/[^。！？\n]+[。！？]?|\n/g)||[]){
   if(current.length+sentence.length>max&&current){result.push(current.trim());current=''}
   current+=sentence;
  }
  if(current.trim())result.push(current.trim());return result;
 }
 function highlights(s){return (s.highlights||[]).filter(h=>typeof h==='string'&&s.paragraphs.some(p=>p.includes(h))).slice(0,3)}
 const markLabels={motivation:'动机',claim:'主张',method:'方法',evidence:'证据',limit:'边界'};
 function marked(text,terms){
  let at=0,out='';while(at<text.length){
   let found=null;
   for(const item of terms){
    const term=typeof item==='string'?item:item?.quote;
    if(!term||typeof term!=='string')continue;
    const pos=text.indexOf(term,at);
    if(pos>=0&&(!found||pos<found.pos||pos===found.pos&&term.length>found.term.length))found={pos,term,item};
   }
   if(!found){out+=escape(text.slice(at));break}
   const {item,term}=found;
   const label=Object.hasOwn(markLabels,item.kind)?markLabels[item.kind]:'';
   const badge=label?(item.focus===true?'★ ':'')+label:'';
   const attrs=label?` class="reading-mark mark-${item.kind}" data-label="${badge}" aria-description="${label}${item.focus===true?'，对应研究关注点':''}"`:'';
   out+=escape(text.slice(at,found.pos))+'<mark'+attrs+'>'+escape(term)+'</mark>';at=found.pos+found.term.length;
  }return out;
 }
 // Only explicit math is interpreted in prose. Legacy equation notes may also
 // use symbols verified against their own equation, never arbitrary snake_case.
 function equationSymbols(latex){
  const symbols=new Map();
  const source=String(latex||'').replace(/\\(?:vec|hat|bar|tilde|mathbf|mathrm)\{([A-Za-z])\}(?=[_^])/g,' $1');
  for(const m of source.matchAll(/(?<![A-Za-z\\])[A-Za-z](?:[_^](?:\{[A-Za-z0-9]+\}|[A-Za-z0-9]))+/g)){
   const symbol=m[0];symbols.set(symbol,symbol);
   symbols.set(symbol.replace(/\{([A-Za-z0-9]+)\}/g,'$1'),symbol);
  }
  return symbols;
 }
 function renderInline(value,formula,plain){
  const text=String(value??'');
  const render=(latex,display=false)=>{
   try{return formula?formula(latex,display):root.katex?root.katex.renderToString(latex,{throwOnError:false,displayMode:display,trust:false}):escape(latex)}catch{return escape(latex)}
  };
  const pattern=/`[^`\n]+`|https?:\/\/[^\s<>]+|\$\$[\s\S]+?\$\$|\\\[[\s\S]+?\\\]|(?<![\\$])\$(?!\$)[^$\n]+?\$(?!\$)|\\\([^\n]*?\\\)/g;
  let out='',at=0;
  for(const m of text.matchAll(pattern)){
   out+=plain(text.slice(at,m.index),render);const token=m[0];
   if(token.startsWith('`'))out+='<code>'+escape(token.slice(1,-1))+'</code>';
   else if(/^https?:/.test(token))out+=escape(token);
   else{const display=token.startsWith('$$')||token.startsWith('\\['),width=token.startsWith('$')&&!display?1:2;out+=render(token.slice(width,-width),display)}
   at=m.index+token.length;
  }
  return out+plain(text.slice(at),render);
 }
 function inline(value,formula,terms=[],symbols=new Map()){
  return renderInline(value,formula,(value,render)=>{
   if(!symbols.size)return marked(value,terms);
   const pattern=new RegExp('(?<![A-Za-z0-9_\\\\])('+[...symbols.keys()].sort((a,b)=>b.length-a.length).map(s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')(?![A-Za-z0-9_])','g');
   let out='',at=0;
   for(const m of value.matchAll(pattern)){out+=marked(value.slice(at,m.index),terms)+render(symbols.get(m[0]));at=m.index+m[0].length}
   return out+marked(value.slice(at),terms);
  });
 }
 // Some catalogues retain the script braces but omit math delimiters and the
 // backslash on Greek names. Only infer math when the script is explicit.
 const greekNames=new Set('alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi omicron pi varpi rho varrho sigma varsigma tau upsilon phi varphi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Upsilon Phi Psi Omega'.split(' '));
 function metadataInline(value,formula){
  return renderInline(value,formula,(text,render)=>{
   const scripts=/(?<![A-Za-z0-9_\\])(\\?[A-Za-z]+|[Α-Ωα-ω])((?:[_^]\{[A-Za-z0-9.+-]+\})+)(?![A-Za-z0-9_])/g;
   let out='',at=0;
   for(const match of text.matchAll(scripts)){
    const base=match[1],name=base.replace(/^\\/,'');
    if(!greekNames.has(name)&&base.length!==1)continue;
    const latex=(greekNames.has(name)?'\\'+name:base)+match[2];
    out+=escape(text.slice(at,match.index))+render(latex);
    at=match.index+match[0].length;
   }
   return out+escape(text.slice(at));
  });
 }
 function equationNoteHTML(e,mode,formula){
  return equationNotes(e,mode).map(t=>'<p>'+inline(references(t),formula,[],equationSymbols(e.latex))+'</p>').join('');
 }
 function references(value){return String(value??'').replace(/左(?:侧)?(?:子)?图/g,'Left').replace(/右(?:侧)?(?:子)?图/g,'Right').replace(/（左）|\(左\)/g,'(Left)').replace(/（右）|\(右\)/g,'(Right)').replace(/(图|表)\s*([A-Z]?\d+(?:[.\-]\d+)*[a-z]?|[A-Z]\.\d+)/g,(_,kind,n)=>(kind==='图'?'Figure ':'Table ')+n)}
 function paperSection(info){
  const paragraphs=[];
  if(!info)paragraphs.push('尚未整理作者、单位和项目链接，可点击“论文相关”标题更新。');
  else{
   const name=a=>{const extras=[];if(a.chinese_name?.verified===true&&a.chinese_name?.name)extras.push(a.chinese_name.name);const citation=a.manual_citation?.source==='manual'?a.manual_citation:(a.scholar?.verified===true&&['Google Scholar','Semantic Scholar'].includes(a.scholar?.source)?a.scholar:null);if(Number.isInteger(citation?.count)&&citation.count>=0)extras.push(citation.count);return a.name+(extras.length?'（'+extras.join(' ')+'）':'')};
   const authors=info.authors||[],corresponding=authors.filter(a=>a.corresponding===true);
   if(authors.length)paragraphs.push('作者：'+name(authors[0])+(corresponding.length?'　通讯：'+corresponding.map(name).join('、'):''));
   const organizations=info.organizations||[...new Set(authors.flatMap(a=>a.affiliations||[]))];
   if(organizations.length)paragraphs.push('组织：'+organizations.map((v,i)=>(organizations.length>1?(i+1)+'. ':'')+v).join('　'));
   if(info.venue?.verified===true&&info.venue?.name)paragraphs.push('期刊/会议：'+info.venue.name);
   if(info.project_url)paragraphs.push('项目链接：'+info.project_url);
   if(info.code_url)paragraphs.push('代码链接：'+info.code_url);
  }
  return {key:'paper_info',title:'论文相关',paragraphs,highlights:[],pages:[],figures:[],equations:[]};
 }
 function equationNotes(e,mode){return (mode==='deep'?[e.meaning,e.implementation]:[e.meaning||e.implementation]).filter(t=>typeof t==='string'&&t.trim())}
 function sections(report){return [paperSection(report.paper_info),...report.sections.filter(s=>s.key!=='paper_info'&&!/论文身份|论文相关/.test(s.title))]}
 function sectionBody(s,interactive=false,formula){
  if(s.key==='paper_info')return s.paragraphs.map(p=>{
   let html=escape(p).replace(/https?:\/\/[^\s]+/g,url=>'<a href="'+url+'" target="_blank" rel="noopener">'+url+'</a>');
   if(interactive&&p.startsWith('作者：'))html=html.replace(/^作者：/,'<button type="button" class="metadata-action" data-citation-role="first" title="填写第一作者引用量" aria-label="作者：填写第一作者引用量">作者</button>：').replace('　通讯：','　<button type="button" class="metadata-action" data-citation-role="corresponding" title="填写通讯作者引用量" aria-label="通讯：填写通讯作者引用量">通讯</button>：');
   return '<p>'+html+'</p>';
  }).join('');
  if(s.key==='abstract')return `<div class="abstract-box">${s.paragraphs.map(p=>`<p>${metadataInline(references(p),formula)}</p>`).join('')}</div>`;
  const typed=(s.annotations||[]).map(m=>({...m,quote:references(m.quote)}));
  const terms=[...typed,...highlights(s).map(references).filter(h=>!typed.some(m=>m.quote.includes(h)||h.includes(m.quote)))];
  // Keep math-bearing paragraphs intact so punctuation/newlines inside LaTeX
  // cannot split a delimiter pair before rendering.
  return s.paragraphs.flatMap(p=>/\$|\\[([]/.test(p)?[references(p)]:chunks(references(p))).map(p=>`<p>${inline(p,formula,terms)}</p>`).join('');
 }
 function label(f){
  const match=String(f.caption||'').match(/^\s*(Figure|Fig\.?|Table|图|表)\s*([A-Z]\.\d+|[A-Z]?\d+(?:[.\-]\d+)*|[IVX]+)(?=\s|[:：.．|｜]|$)/i);
  if(match)return (/^(table|表)$/i.test(match[1])?'Table ':'Figure ')+match[2];
  return f.kind==='table'?'Table':'Figure'; // Never invent a source number from an internal ID.
 }
 function caption(f){
  let text=f.caption_zh?.trim()||(/[\u4e00-\u9fff]/.test(f.caption||'')?f.caption:'');
  text=text.replace(/^PDF\s*第\s*[\d、,\s]+\s*页\s*[·:：]?\s*/i,'').replace(/^\s*(?:Figure|Fig\.?|Table|图|表)\s*(?:[A-Z]\.\d+|[A-Z]?\d+(?:[.\-]\d+)*|[IVX]+)\s*[:：.．|｜]?\s*/i,'');
  return label(f)+(text?': '+references(text):'');
 }
 function sectionContent(s,figure,equation,formula){
  if(s.key==='abstract')return sectionBody(s,false,formula);
  const blocks=s.blocks||[s];
  return blocks.map(b=>(b.figure_first||s.blocks?(b.figures||[]).map(figure).join(''):'')+sectionBody(b,false,formula)+(b.equations||[]).map(equation).join('')+(!b.figure_first&&!s.blocks?(b.figures||[]).map(figure).join(''):'')).join('');
 }
 const api={translationText,figureWidth,inline,metadataInline,equationSymbols,equationNoteHTML,equationNotes,sections,paperSection,references,label,sectionContent,escape,theme,chunks,highlights,marked,sectionBody,caption};
 if(typeof module!=='undefined')module.exports=api;else root.ReportView=api;
})(globalThis);
