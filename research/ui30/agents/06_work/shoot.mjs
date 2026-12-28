import {spawn} from 'node:child_process'; import fs from 'node:fs';
const W='D:/ApexOptions/research/ui30/agents/06_work', U='http://127.0.0.1:8806';
const T=JSON.parse(fs.readFileSync(W+'/book_names.json','utf8'));
const ch=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=9806','--user-data-dir='+W+'/chrome','--no-first-run','about:blank'],{stdio:'ignore'});
const zz=ms=>new Promise(r=>setTimeout(r,ms)); let tab;
for(let i=0;i<40&&!tab;i++){await zz(250);try{tab=(await (await fetch('http://127.0.0.1:9806/json')).json()).find(x=>x.type==='page');}catch{}}
const ws=new WebSocket(tab.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r);
let id=0;const wait={};ws.onmessage=m=>{const d=JSON.parse(m.data);if(wait[d.id]){wait[d.id](d.result||d);delete wait[d.id];}};
const cmd=(method,params={})=>new Promise(r=>{wait[++id]=r;ws.send(JSON.stringify({id,method,params}));});
const set=o=>fetch(U+'/set',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(o)});
await cmd('Page.enable');await cmd('Runtime.enable');
const probe=`(()=>{const codes=${JSON.stringify(Object.keys(T))};const re=new RegExp('(?<![\\\\w.])('+codes.map(c=>c.replace(/\\./g,'\\\\.')).join('|')+')(?![\\\\w.])','g');
 const out=[];const vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden'};
 const words=/Leader|Pullback|Opening[- ]range|Breakout|Filler|Pair|Conductor|Yesterday/;
 const where=e=>{let a=[],n=e;while(n&&n!==document.body&&a.length<3){if(n.id){a.push('#'+n.id);break}a.push(n.className&&n.className.split?'.'+n.className.split(' ')[0]:n.tagName);n=n.parentElement}return a.reverse().join(' ')};
 const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=tw.nextNode()){const e=n.parentElement,t=n.data.trim();if(!t||!vis(e)||e.closest('script,style'))continue;
  const code=t.match(re),w=words.test(t);if(!code&&!w)continue;let cut=false;for(let p=e,k=0;p&&k<3;p=p.parentElement,k++){const s=getComputedStyle(p);if(s.overflowX!=='visible'&&p.scrollWidth>p.clientWidth+1)cut=true}
  out.push({where:where(e),text:t.slice(0,110),code:code?[...new Set(code)]:null,cut})}return {title:document.title,out}})()`;
const all={};
for(const [sc,book] of [['pending','apex_edge'],['held','apex_edge'],['held','spot_orb45'],['held','lvl_trail_re'],['pending','m2.0_s0.5'],['sold','spot_orb45'],['sold','t28_fill']]) for(const width of [1536,390]){
  await cmd('Emulation.setDeviceMetricsOverride',{width,height:900,deviceScaleFactor:1,mobile:false});
  if(sc==='sold'){await set({sc:'held',book});await cmd('Page.navigate',{url:U+'/'});await zz(3000);await set({sc,book});await zz(1500);}   // a sale is seen, not loaded
  else {await set({sc:'flat',book});await cmd('Page.navigate',{url:U+'/'});await zz(2500);await set({sc,book});await zz(1800);}
  const r=await cmd('Runtime.evaluate',{expression:probe,returnByValue:true}); const k=sc+'_'+book+'_'+width; all[k]=r.result.value||r;
  const q=await cmd('Page.captureScreenshot',{format:'png'});fs.writeFileSync(W+'/'+k+'.png',Buffer.from(q.data,'base64'));
  if(sc==='held'){await cmd('Page.navigate',{url:U+'/'});await zz(2500);const x=await cmd('Runtime.evaluate',{expression:"document.querySelector('#posband .pb-book')?.textContent",returnByValue:true});all[k].reloaded=x.result.value;}
}
fs.writeFileSync(W+'/measured.json',JSON.stringify(all,null,1)); try{await cmd('Browser.close')}catch{} ; ch.kill(); process.exit(0);
