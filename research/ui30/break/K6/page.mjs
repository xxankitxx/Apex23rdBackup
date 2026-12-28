// One headless Chrome (port 9866) on the REAL gateway of the rehearsal, with the browser's clock moved as the others.
//   node page.mjs OUTDIR MINUTES EVERY_S WIDTHxHEIGHT [--keep]   writes pictures and page.log
import {spawn,execFileSync} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';
const [,,OUT,MIN,EVERY,SIZE='1536x864']=process.argv,[W,H]=SIZE.split('x').map(Number);
const RUN=process.env.K6_RUN,URL_='http://127.0.0.1:'+(process.env.K6_PORT||9466)+'/'+(process.env.K6_QUERY||'');
fs.mkdirSync(OUT,{recursive:true});const profile=path.join(RUN,'chrome_k6_'+process.pid);fs.mkdirSync(profile,{recursive:true});
const log=(...a)=>{const l=new Date().toTimeString().slice(0,8)+' '+a.join(' ');console.log(l);};
const chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=9866','--user-data-dir='+profile,`--window-size=${W},${H}`,'--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--mute-audio','--hide-scrollbars',...(process.env.K6_NET?[]:['--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1']),'about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));let ws,n=0;const wait=new Map(),errors=new Map(),net={bad:new Map(),files:new Map()};
const send=(m,p={})=>new Promise((ok,no)=>{const id=++n;wait.set(id,[ok,no]);ws.send(JSON.stringify({id,method:m,params:p}));});
const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
const reqs=new Map();
try{
  let page;for(let i=0;i<600&&!page;i++){await sleep(100);try{page=(await (await fetch('http://127.0.0.1:9866/json')).json()).find(x=>x.type==='page');}catch{}}
  ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id);wait.delete(d.id);d.error?b(Error(d.error.message)):a(d.result);return;}
    const p=d.params,add=x=>errors.set(x,(errors.get(x)||0)+1);
    if(d.method==='Runtime.exceptionThrown')add('EXCEPTION '+(p.exceptionDetails.exception?.description||p.exceptionDetails.text).slice(0,300));
    if(d.method==='Runtime.consoleAPICalled'&&['error','warning'].includes(p.type))add('console '+p.args.map(a=>a.value??a.description).join(' ').slice(0,300));
    if(d.method==='Network.responseReceived'){const u=new URL(p.response.url).pathname;net.files.set(u,[p.response.status,p.response.headers['cache-control']||p.response.headers['Cache-Control'],p.response.fromDiskCache]);if(p.response.status>=400)net.bad.set(u+' '+p.response.status,(net.bad.get(u+' '+p.response.status)||0)+1);}};
  await send('Runtime.enable');await send('Page.enable');await send('Network.enable');
  await send('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:false});
  const off=JSON.parse(fs.readFileSync(path.join(RUN,'offset.json'),'utf8')).offset_ms;
  await send('Page.addScriptToEvaluateOnNewDocument',{source:`(()=>{const R=Date,O=${off};window.Date=class extends R{constructor(...a){a.length?super(...a):super(R.now()-O);}static now(){return Math.floor(R.now()-O);}};window.__loads=(window.__loads||0)+1;})()`});
  for(let i=0;;i++){const r=await send('Page.navigate',{url:URL_});if(!r.errorText)break;if(i>60)throw Error(r.errorText);await sleep(1000);}
  log('opened',URL_);
  const t0=Date.now(),LOOK=process.env.K6_LOOK||`(()=>{const t=s=>{const e=document.querySelector(s);return !e?null:!e.getClientRects().length?'(hidden) '+e.textContent.trim().replace(/\\s+/g,' ').slice(0,60):e.innerText.trim().replace(/\\s+/g,' ').slice(0,300)};
    return {clock:new Date().toTimeString().slice(0,8),build:t('#buildStamp'),card:t('#liveCard')||t('#posband'),call:t('#insCall'),health:t('#dashboardHealth'),banner:t('#banner'),nodes:document.querySelectorAll('*').length}})()`;
  for(let k=0;Date.now()-t0<MIN*60000;k++){
    await sleep(Math.max(0,t0+(k+1)*EVERY*1000-Date.now()));
    if((process.env.K6_RELOAD||'').split(',').includes(String(k))){await send('Page.reload');log('F5');await sleep(12000);}
    let v;try{v=await js(LOOK);}catch(e){v='EVAL '+e.message;}
    log(JSON.stringify(v));
    const file=path.join(OUT,String(k).padStart(3,'0')+'.png');
    try{const r=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(file,Buffer.from(r.data,'base64'));}catch(e){log('no picture',e.message);}
  }
  log('files',JSON.stringify([...net.files].map(([u,v])=>[u,...v])));
  log('bad answers',JSON.stringify([...net.bad]));log('errors',JSON.stringify([...errors]));
}catch(e){log('FAILED',e.stack);}
try{await Promise.race([send('Browser.close'),sleep(1500)]);}catch{}
await sleep(500);
try{execFileSync('powershell',['-NoProfile','-Command',`Get-CimInstance Win32_Process | ? {$_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'chrome_k6_${process.pid}(\\D|$)'} | % {Stop-Process -Id $_.ProcessId -Force -EA 0}`],{stdio:'ignore',timeout:30000});}catch{}
chrome.kill();await sleep(300);try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:8,retryDelay:250});}catch{}
process.exit(0);
