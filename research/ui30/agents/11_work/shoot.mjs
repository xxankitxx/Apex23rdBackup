// screenshots every state, and checks that no box moves between states and no text is cut
import {spawn} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const dir=import.meta.dirname,ver=process.argv[2];const ch=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--disable-gpu','--hide-scrollbars','--remote-debugging-port=9311','--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1','--user-data-dir='+path.join(dir,'prof'),'about:blank'],{stdio:'ignore'});
const z=ms=>new Promise(r=>setTimeout(r,ms));let tg;for(let i=0;i<40&&!tg;i++){await z(250);try{tg=(await(await fetch('http://127.0.0.1:9311/json')).json()).find(t=>t.type=='page')}catch{}}
const ws=new WebSocket(tg.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const w={};ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.method=='Runtime.exceptionThrown')console.log('ERR',m.params.exceptionDetails.exception?.description);w[m.id]?.(m.result)};
const c=(method,params={})=>new Promise(r=>{w[++id]=r;ws.send(JSON.stringify({id,method,params}))});const ev=async e=>(await c('Runtime.evaluate',{expression:e,returnByValue:true})).result.value;
await c('Runtime.enable');await c('Page.enable');fs.mkdirSync(path.join(dir,ver),{recursive:true});
for(const [W,H] of [[1366,768],[1920,1080]]){await c('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:false});await c('Page.navigate',{url:pathToFileURL(path.join(dir,'tug.html')).href});await z(700);let base;
 for(let s=0;s<12;s++){await ev(`document.querySelector('[data-i="${s}"]').click()`);await z(2700);
  const g=await ev(`(()=>{const c=document.getElementById('card'),B={};for(const e of c.querySelectorAll('div,section')){if(['fill','knot','bought'].includes(e.id))continue;const r=e.getBoundingClientRect();B[(e.id||e.className.replace(' out',''))+'@'+[...c.querySelectorAll('div,section')].indexOf(e)]=[r.top,r.height].map(Math.round).join()}
   const cut=[...c.querySelectorAll('span,b,div,small')].filter(e=>e.scrollWidth>e.clientWidth+1&&e.clientWidth>0&&!e.closest('.rope')&&getComputedStyle(e).display!='inline').map(e=>e.id||e.className||e.textContent);
   const pts=[...document.querySelectorAll('.r:not(.sum) .p')].map(e=>+e.textContent.replace('−','-').replace('–','0')).reduce((a,b)=>a+b,0),T=+document.getElementById('total').textContent.replace('−','-');
   const over=(a,b)=>{const p=document.getElementById(a).getBoundingClientRect(),q=document.getElementById(b).getBoundingClientRect();return p.right>q.left};
   return {B,cut,pts,T,h:Math.round(c.getBoundingClientRect().height),bottom:Math.round(c.getBoundingClientRect().bottom),sw:document.documentElement.scrollWidth}})()`);
  base??=g.B;const mv=Object.keys(g.B).filter(k=>g.B[k]!=base[k]);console.log(W,s+1,'card',g.h,'bottom',g.bottom,'pagew',g.sw,'sum',g.pts,g.pts==g.T?'=':'<> ',g.T,'moved',mv.join('|')||'none','cut',g.cut.join('|')||'none');
  fs.writeFileSync(path.join(dir,ver,`${W}_${String(s+1).padStart(2,'0')}.png`),Buffer.from((await c('Page.captureScreenshot')).data,'base64'))}}
ws.close();ch.kill();
