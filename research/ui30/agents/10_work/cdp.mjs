// usage: node cdp.mjs <jobs.json>  jobs: [{url,w,h,js?,wait?,out,full?}]
import {spawn} from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path';
const here=path.dirname(process.argv[1]); const jobs=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const port=9810, prof=path.join(process.env.TEMP,'apex_ui30_10_prof');
const ch=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port='+port,'--user-data-dir='+prof,'--no-first-run','--hide-scrollbars','--allow-file-access-from-files','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','about:blank'],{stdio:'ignore'});
const zz=ms=>new Promise(r=>setTimeout(r,ms));
let t; for(let i=0;i<200;i++){ try{ t=(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page'); if(t)break }catch{} await zz(250) }
const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r);
let id=0; const wait=new Map(); ws.onmessage=e=>{const m=JSON.parse(e.data); if(wait.has(m.id)){wait.get(m.id)(m.result||m);wait.delete(m.id)} if(m.method==='Runtime.exceptionThrown')console.log('EXC',m.params.exceptionDetails.exception?.description)};
const send=(method,params={})=>new Promise(r=>{wait.set(++id,r);ws.send(JSON.stringify({id,method,params}))});
await send('Page.enable'); await send('Runtime.enable');
let last='';
for(const j of jobs){
  await send('Emulation.setDeviceMetricsOverride',{width:j.w,height:j.h,deviceScaleFactor:1,mobile:false});
  if(j.url!==last){ await send('Page.navigate',{url:j.url}); last=j.url; await zz(j.load||1500); }
  if(j.js){ const r=await send('Runtime.evaluate',{expression:j.js,awaitPromise:true,returnByValue:true}); if(r.exceptionDetails)console.log('ERR',r.exceptionDetails.exception?.description); else if(r.result?.value!==undefined)console.log(j.out||'',JSON.stringify(r.result.value)); }
  await zz(j.wait||300);
  if(j.out){ const s=await send('Page.captureScreenshot',{format:'png'}); fs.writeFileSync(path.join(here,j.out),Buffer.from(s.data,'base64')); }
}
await Promise.race([send('Browser.close'),zz(1500)]); ch.kill(); await 0; process.exit(0);
