// K6: does a slow page fall behind the market, and does it say so? One headless Chrome (9866) on PORT; the page's processor is
// slowed on purpose (Emulation.setCPUThrottlingRate) by each rate in turn. Every 3 s: how old the publication on the screen is
// (the browser's clock less the gateway's own stamp in it), and what the card says.
//   node lag.mjs OUT.json "rate:seconds,rate:seconds"        env K6_RUN (offset.json) for the real gateway, K6_PORT, K6_QUERY
import {spawn,execFileSync} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const HERE=path.dirname(fileURLToPath(import.meta.url)),[,,OUT,PLAN]=process.argv,RUN=process.env.K6_RUN;
const profile=path.join(HERE,'run','chrome_k6_'+process.pid);fs.mkdirSync(profile,{recursive:true});
const sleep=ms=>new Promise(r=>setTimeout(r,ms)),log=(...a)=>console.log(new Date().toTimeString().slice(0,8),...a);
const chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=9866','--user-data-dir='+profile,'--window-size=1536,864','--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--mute-audio','--hide-scrollbars','--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1','about:blank'],{stdio:'ignore'});
let ws,n=0;const wait=new Map();const send=(m,p={})=>new Promise((a,b)=>{const id=++n;wait.set(id,[a,b]);ws.send(JSON.stringify({id,method:m,params:p}));});
const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
const rows=[];
try{
  let page;for(let i=0;i<600&&!page;i++){await sleep(100);try{page=(await (await fetch('http://127.0.0.1:9866/json')).json()).find(x=>x.type==='page');}catch{}}
  ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id);wait.delete(d.id);d.error?b(Error(d.error.message)):a(d.result);}};
  await send('Runtime.enable');await send('Page.enable');await send('Emulation.setDeviceMetricsOverride',{width:1536,height:864,deviceScaleFactor:1,mobile:false});
  const off=RUN?JSON.parse(fs.readFileSync(path.join(RUN,'offset.json'),'utf8')).offset_ms:0;
  await send('Page.addScriptToEvaluateOnNewDocument',{source:(off?`(()=>{const R=Date,O=${off};window.Date=class extends R{constructor(...a){a.length?super(...a):super(R.now()-O);}static now(){return Math.floor(R.now()-O);}};})();`:'')+
    `(()=>{const W=window.WebSocket;window.__m={n:0,open:0};window.WebSocket=class extends W{constructor(...a){super(...a);window.__m.open++;this.addEventListener('message',e=>{if(e.data.length>5000)window.__m.n++;});}};})()`});
  for(let i=0;;i++){const r=await send('Page.navigate',{url:`http://127.0.0.1:${process.env.K6_PORT||9466}/${process.env.K6_QUERY||''}`});if(!r.errorText)break;if(i>60)throw Error(r.errorText);await sleep(1000);}
  for(let i=0;i<600;i++){await sleep(200);try{if(await js('typeof S!=="undefined"&&!!S&&!!S.now&&(!window.__rig||window.__rig.ready!==false)'))break;}catch{}}
  await sleep(8000);
  const LOOK=`(()=>{const c=document.querySelector('#liveCard'),b=c||document.querySelector('#posband')||document.body;return {lag:+(Date.now()/1000-S.gateway_time_s).toFixed(1),market:String(S.now).slice(-8),clock:new Date(Date.now()+19800000).toISOString().slice(11,19),got:__m.n,sockets:__m.open,stale:document.body.classList.contains('stale'),says:(document.querySelector('#liveCard .lc-live, #liveCard [class*=status], #liveCard [class*=fresh]')?.innerText||'').slice(0,40),text:b.innerText.replace(/\\s+/g,' ').slice(0,110),banner:(document.querySelector('#stale,#staleBar,.stale-banner,#banner')?.innerText||'').slice(0,120)}})()`;
  for(const step of PLAN.split(',')){
    const [rate,secs]=step.split(':').map(Number);await send('Emulation.setCPUThrottlingRate',{rate});const t0=Date.now(),g0=await js('__m.n');
    const loop='(()=>{const a=[];for(let k=0;k<7;k++){const t=performance.now();let x=0;for(let i=0;i<6e6;i++)x=(x+i*7)%1000003;a.push(performance.now()-t);}return a.sort((p,q)=>p-q)[3];})()';   // how slow is the page really? the middle of 7 fixed loops
    const cal=await js(loop);log('rate',rate,'fixed loop ms',cal.toFixed(1));
    while(Date.now()-t0<secs*1000){await sleep(3000);const a=Date.now(),v=await js(LOOK);v.rate=rate;v.answer_s=+((Date.now()-a)/1000).toFixed(1);rows.push(v);log(JSON.stringify(v));}
    log('rate',rate,'publications a second',(((await js('__m.n'))-g0)/((Date.now()-t0)/1000)).toFixed(2));
    const r=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(OUT.replace(/\.json$/,'')+`_r${rate}_${rows.length}.png`,Buffer.from(r.data,'base64'));
  }
  fs.writeFileSync(OUT,JSON.stringify(rows));
}catch(e){log('FAILED',e.stack);}
try{await Promise.race([send('Browser.close'),sleep(1500)]);}catch{}
await sleep(500);
try{execFileSync('powershell',['-NoProfile','-Command',`Get-CimInstance Win32_Process | ? {$_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'chrome_k6_${process.pid}(\\D|$)'} | % {Stop-Process -Id $_.ProcessId -Force -EA 0}`],{stdio:'ignore',timeout:30000});}catch{}
chrome.kill();await sleep(300);try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:8,retryDelay:250});}catch{}
process.exit(0);
