// K6 part 2: how long until the owner sees the page when the outside font server does not answer (internet half dead), and what the page says
// before the engine has spoken. A silent server of mine on 8866 stands for Google's font server: it takes the call and never answers.
//   node open.mjs OUT_PREFIX SECONDS        env K6_RUN (offset.json), K6_FONTS=hang|none
import net from 'node:net';import {spawn,execFileSync} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const HERE=path.dirname(fileURLToPath(import.meta.url)),[,,OUT,SECS]=process.argv,hang=(process.env.K6_FONTS||'hang')==='hang';
const log=(...a)=>console.log(new Date().toTimeString().slice(0,8),...a),sleep=ms=>new Promise(r=>setTimeout(r,ms));
let calls=0;const socks=[];const srv=net.createServer(s=>{calls++;socks.push(s);s.on('error',()=>{});s.on('data',()=>{});}).listen(8866,'127.0.0.1');
const profile=path.join(HERE,'run','chrome_k6_'+process.pid);fs.mkdirSync(profile,{recursive:true});
const rules=(hang?'MAP fonts.googleapis.com 127.0.0.1:8866 , MAP fonts.gstatic.com 127.0.0.1:8866 , ':'')+'MAP * ~NOTFOUND , EXCLUDE 127.0.0.1';
const chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=9866','--user-data-dir='+profile,'--window-size=1536,864','--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--mute-audio','--hide-scrollbars','--host-resolver-rules='+rules,'about:blank'],{stdio:'ignore'});
let ws,n=0;const wait=new Map();const send=(m,p={})=>new Promise((a,b)=>{const id=++n;wait.set(id,[a,b]);ws.send(JSON.stringify({id,method:m,params:p}));});
const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
try{
  let page;for(let i=0;i<600&&!page;i++){await sleep(100);try{page=(await (await fetch('http://127.0.0.1:9866/json')).json()).find(x=>x.type==='page');}catch{}}
  ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id);wait.delete(d.id);d.error?b(Error(d.error.message)):a(d.result);}};
  await send('Runtime.enable');await send('Page.enable');await send('Emulation.setDeviceMetricsOverride',{width:1536,height:864,deviceScaleFactor:1,mobile:false});
  const off=JSON.parse(fs.readFileSync(path.join(process.env.K6_RUN,'offset.json'),'utf8')).offset_ms;
  await send('Page.addScriptToEvaluateOnNewDocument',{source:`(()=>{const R=Date,O=${off};window.Date=class extends R{constructor(...a){a.length?super(...a):super(R.now()-O);}static now(){return Math.floor(R.now()-O);}};})()`});
  const t0=Date.now();send('Page.navigate',{url:'http://127.0.0.1:9466/'}).catch(()=>{});log('opened, fonts',hang?'hang':'refused');
  const LOOK=`(()=>{const p=performance.getEntriesByType('paint').find(x=>x.name==='first-contentful-paint'),t=s=>{const e=document.querySelector(s);return !e?null:!e.getClientRects().length?'(hidden)':e.innerText.trim().replace(/\\s+/g,' ').slice(0,130)};let a=null,b=null;try{const x=ApexInsights.view(),y=ApexTrade.view();a=x.state+' '+x.note;b=y.state;}catch{}return {since:Math.round(performance.now()),painted:p?Math.round(p.startTime):null,sheets:document.styleSheets.length,scripts:typeof S!=='undefined',now:typeof S!=='undefined'&&S?S.now.slice(-8):null,stale:t('#stale'),card:t('#liveCard'),pill:t('#liveCard .lc-live')||t('#liveCard [class*=lc-fresh]'),light:[document.querySelector('#dot')?.className,t('#feed')],score:a,trade:b}})()`;
  let shots=0;const at=[4,20,45,90];
  while(Date.now()-t0<SECS*1000){await sleep(2500);let v;try{v=await Promise.race([js(LOOK),sleep(4000).then(()=>'no answer in 4 s')]);}catch(e){v=e.message.slice(0,120);}
    log(((Date.now()-t0)/1000).toFixed(1)+' s','font calls',calls,JSON.stringify(v));
    if(shots<at.length&&Date.now()-t0>at[shots]*1000){const r=await Promise.race([send('Page.captureScreenshot',{format:'png'}),sleep(6000)]);if(r?.data)fs.writeFileSync(OUT+'_'+at[shots]+'s.png',Buffer.from(r.data,'base64'));else log('no picture at',at[shots]);shots++;}}
}catch(e){log('FAILED',e.stack);}
try{await Promise.race([send('Browser.close'),sleep(1500)]);}catch{}
for(const s of socks)s.destroy();srv.close();await sleep(500);
try{execFileSync('powershell',['-NoProfile','-Command',`Get-CimInstance Win32_Process | ? {$_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'chrome_k6_${process.pid}(\\D|$)'} | % {Stop-Process -Id $_.ProcessId -Force -EA 0}`],{stdio:'ignore',timeout:30000});}catch{}
chrome.kill();await sleep(300);try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:8,retryDelay:250});}catch{}
process.exit(0);
