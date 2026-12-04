/* A quiet entry into discussion, with a reading anchor across layout changes. */
(function(root){
 const entries=new Map();
 const blocks=column=>[...column.querySelectorAll('h1,h2,h3,h4,p,li,figure,table,textarea')].filter(el=>!el.closest('figure,table,li')||el.matches('figure,table,li'));
 function capture(column,split){
  if(!column)return null;
  const top=split?column.getBoundingClientRect().top+16:24;
  const elements=blocks(column),index=elements.findIndex(el=>el.getBoundingClientRect().bottom>top);
  if(index<0)return null;
  const rect=elements[index].getBoundingClientRect();
  return {index,fraction:Math.max(0,(top-rect.top)/Math.max(1,rect.height)),offset:Math.max(0,rect.top-top),atStart:!split&&column.getBoundingClientRect().top>top};
 }
 function restore(column,snapshot,split){
  if(!column||!snapshot)return;
  const el=blocks(column)[snapshot.index];if(!el)return;
  if(split)window.scrollTo({top:0,behavior:'instant'});
  if(split&&snapshot.atStart){column.scrollTop=0;return;}
  const rect=el.getBoundingClientRect(),top=split?column.getBoundingClientRect().top+16:24;
  const delta=rect.top+rect.height*snapshot.fraction-top-snapshot.offset;
  if(split)column.scrollTop+=delta;
  else window.scrollTo({top:window.scrollY+delta,behavior:'instant'});
 }
 function disconnect(target){
  for(const button of target?[target]:entries.keys()){
   entries.get(button)?.disconnect();
   entries.delete(button);
   button.hidden=true;
   button.onclick=null;
  }
 }
 function connect(top,button,open){
  if(!button)return;
  disconnect(button);
  if(!top||top.getAttribute('aria-expanded')==='true')return;
  button.onclick=open;
  const update=()=>{button.hidden=!(top.isConnected&&top.getBoundingClientRect().bottom<=0)};
  const observer=new IntersectionObserver(update,{threshold:0});
  entries.set(button,observer);
  observer.observe(top);
  update();
 }
 root.ReadingChatEntry={capture,restore,connect,disconnect};
})(globalThis);
