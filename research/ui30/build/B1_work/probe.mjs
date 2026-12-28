// Opens the test page once and prints the live view every N ms; can reload the page in the middle.
//   node probe.mjs --url URL --seconds 60 [--reload 20] [--every 1000] [--out F.jsonl] [--shot 5,30 --pic DIR/name] [--expr JS]
import {spawn,execFileSync} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';
const HERE='D:/ApexOptions/research/ui30/build/B1_work';
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];},sleep=ms=>new Promise(r=>setTimeout(r,ms));
const profile=path.join(HERE,'chrome_p'+process.pid);fs.mkdirSync(profile,{recursive:true});
const [W,H]=arg('size','1366x768').split('x').map(Number);
const chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=0','--user-data-dir='+path.resolve(profile),
  `--window-size=${W},${H}`,'--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--mute-audio','--hide-scrollbars','about:blank'],{stdio:'ignore'});
let ws,n=0;const wait=new Map(),errors=[];
const send=(method,params={})=>new Promise((ok,no)=>{const id=++n;wait.set(id,[ok,no]);ws.send(JSON.stringify({id,method,params}));});
const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
const EXPR=arg('expr',`(()=>{const v=window.ApexInsights?.view?.();if(!v)return null;const q=s=>document.querySelector('#liveCard [data-live="'+s+'"]')?.textContent?.trim();
 return {st:v.state,tot:v.shown,w:v.word,n:v.answered,note:v.note,age:v.ageMs==null?null:Math.round(v.ageMs/100)/10,dom:[q('total'),q('word')],
 rows:v.rows.map(r=>r.id.slice(0,4)+' '+(r.points??'-')+' '+r.state+(r.ageMs!=null&&r.ageMs>1500?' '+Math.round(r.ageMs/1000)+'s':'')).join(' | '),ev:v.rows[0].say,
 head:document.getElementById('insHeadline')?.textContent.replace(/\\s+/g,' ').slice(0,150),proof:document.getElementById('proofStatus')?.textContent}})()`);
let code=0;
const close=async()=>{try{await Promise.race([send('Browser.close'),sleep(1500)]);}catch{}
  await sleep(300);try{execFileSync('powershell',['-NoProfile','-Command',`Get-CimInstance Win32_Process | ? {$_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'chrome_p${process.pid}(\\D|$)'} | % {Stop-Process -Id $_.ProcessId -Force -EA 0}`],{stdio:'ignore'});}catch{}
  chrome.kill();await sleep(300);try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:8,retryDelay:250});}catch{}};
try{
  const f=path.join(profile,'DevToolsActivePort');let port;
  for(let i=0;i<300&&!port;i++){await sleep(100);try{port=fs.readFileSync(f,'utf8').split('\n')[0].trim();}catch{}}
  const page=(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page');
  ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id);wait.delete(d.id);d.error?b(Error(d.error.message)):a(d.result);}
    else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text);
    else if(d.method==='Runtime.consoleAPICalled'&&['error','warning'].includes(d.params.type))errors.push(d.params.type+': '+d.params.args.map(a=>a.value??a.description).join(' '));};
  await send('Runtime.enable');await send('Page.enable');await send('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:false});
  const go=async url=>{await send('Page.navigate',{url});for(let i=0;i<900;i++){await sleep(100);try{if(await js('document.readyState==="complete"&&!!window.__rig'))return;}catch{}}};
  // --late MS: the page's stream arrives that much later, as on a busy laptop. --swap name.js=path: serve another copy of one file.
  const late=Number(arg('late','0'));
  if(late)await send('Page.addScriptToEvaluateOnNewDocument',{source:`(()=>{const W=window.WebSocket,d=Object.getOwnPropertyDescriptor(W.prototype,'onmessage'),add=W.prototype.addEventListener;
    const slow=f=>function(e){setTimeout(()=>f.call(this,e),${late});};
    Object.defineProperty(W.prototype,'onmessage',{configurable:true,get(){return d.get.call(this);},set(f){d.set.call(this,f?slow(f):f);}});
    W.prototype.addEventListener=function(k,f,o){return add.call(this,k,k==='message'?slow(f):f,o);};window.__late=${late};})()`});
  const swap=arg('swap','');
  if(swap){const [name,file]=swap.split('='),body=fs.readFileSync(file).toString('base64');const old=ws.onmessage;
    ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.method==='Fetch.requestPaused'){send('Fetch.fulfillRequest',{requestId:d.params.requestId,responseCode:200,responseHeaders:[{name:'Content-Type',value:'text/javascript; charset=utf-8'}],body}).catch(()=>{});return;}old(m);};
    await send('Fetch.enable',{patterns:[{urlPattern:'*'+name+'*'}]});}
  const url=arg('url');await go(url);
  while(!await js('window.__rig.ready!==false'))await sleep(200);
  const t0=Date.now(),total=Number(arg('seconds','30')),every=Number(arg('every','1000')),lines=[];
  let reload=Number(arg('reload','0'))||Infinity,shots=arg('shot','').split(',').filter(Boolean).map(Number);
  for(let k=0;;k++){
    const t=(Date.now()-t0)/1000;if(t>total)break;
    if(t>=reload){reload=Infinity;lines.push({t:+t.toFixed(1),RELOAD:true});console.log('---- reload at',t.toFixed(1));await go(new URL('/',url).href);}
    let r;try{r=await js(EXPR);}catch(e){r={error:String(e.message).slice(0,200)};}
    const row={t:+((Date.now()-t0)/1000).toFixed(1),...r};lines.push(row);
    if(shots.length&&t>=shots[0]){const s=shots.shift(),p=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(arg('pic',path.join(HERE,'probe'))+'_'+s+'.png',Buffer.from(p.data,'base64'));}
    await sleep(Math.max(0,t0+(k+1)*every-Date.now()));
  }
  fs.writeFileSync(arg('out',path.join(HERE,'probe.jsonl')),lines.map(x=>JSON.stringify(x)).join('\n'));
  if(errors.length)console.log('page errors:',[...new Set(errors)].slice(0,12));
}catch(e){console.log('FAILED',e.stack);code=1;}
await close();process.exit(code);
