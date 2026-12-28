// One headless Chrome (port 8872, own profile in this folder): one picture of every state at every size. node shoot.mjs out_dir states sizes [page]
import {spawn} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const HERE=path.dirname(fileURLToPath(import.meta.url)),[dir,states,sizes,page='demo.html',crop]=process.argv.slice(2),out=path.join(HERE,dir);fs.mkdirSync(out,{recursive:true});
const profile=path.join(HERE,'chrome_profile');fs.rmSync(profile,{recursive:true,force:true});fs.mkdirSync(profile,{recursive:true});
const chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=8872','--user-data-dir='+profile,'--window-size=1366,768','--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--mute-audio','--hide-scrollbars','--allow-file-access-from-files','about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));let ws,n=0;const wait=new Map(),errors=[];
const send=(method,params={})=>new Promise((a,b)=>{const id=++n;wait.set(id,[a,b]);ws.send(JSON.stringify({id,method,params}));});
const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
try{
  let tab;for(let i=0;i<300&&!tab;i++){await sleep(100);try{tab=(await (await fetch('http://127.0.0.1:8872/json')).json()).find(x=>x.type==='page');}catch{}}
  if(!tab)throw Error('Chrome did not start');
  ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id);wait.delete(d.id);d.error?b(Error(d.error.message)):a(d.result);}else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description);};
  await send('Runtime.enable');await send('Page.enable');
  for(const size of sizes.split(',')){const [W,H]=size.split('x').map(Number);await send('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:false});
    for(const s of states.split(',')){
      await send('Page.navigate',{url:'file:///'+path.join(HERE,page).replace(/\\/g,'/')+'?state='+s});
      for(let i=0;i<100;i++){await sleep(80);try{if(await js('document.readyState==="complete"&&!!window.__rig&&location.search.includes('+JSON.stringify(s)+')'))break;}catch{}}
      await sleep(250);const p={format:'png'};
      if(crop){const b=await js(`(()=>{const r=document.querySelector(${JSON.stringify(crop)}).getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()`);p.clip={x:b[0],y:b[1],width:b[2],height:b[3],scale:1};}
      const r=await send('Page.captureScreenshot',p),f=path.join(out,`${s}_${W}.png`);fs.writeFileSync(f,Buffer.from(r.data,'base64'));
      const cut=await js(`[...document.querySelectorAll('.ls,.ls *')].filter(e=>e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).overflow!=='visible'&&e.clientWidth).map(e=>e.className+' '+e.scrollWidth+'>'+e.clientWidth).join('; ')`);
      const box=await js(`[...document.querySelectorAll('.ls')].map(e=>{const r=e.getBoundingClientRect();return Math.round(r.width)+'x'+Math.round(r.height)}).join(' ')`);
      console.log(path.basename(f),'boxes',box,cut?'CUT: '+cut:'nothing cut');
    }}
  if(errors.length)console.log('ERRORS',errors);
}finally{try{await send('Browser.close');}catch{}await sleep(600);chrome.kill();await sleep(400);try{fs.rmSync(profile,{recursive:true,force:true});}catch{}}
process.exit(0);
