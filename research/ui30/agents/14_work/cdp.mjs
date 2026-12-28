import {spawn} from 'child_process'; import fs from 'fs';
export async function chrome(port,dir){
 const p=spawn("C:/Program Files/Google/Chrome/Application/chrome.exe",["--headless=new","--disable-gpu","--no-first-run","--hide-scrollbars=false",`--remote-debugging-port=${port}`,`--user-data-dir=${dir}`,"about:blank"],{stdio:'ignore'});
 let t; for(let i=0;i<200;i++){try{t=(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page');if(t)break;}catch{} await sleep(250);}
 const ws=new WebSocket(t.webSocketDebuggerUrl); await new Promise(r=>ws.onopen=r);
 let id=0;const m=new Map();ws.onmessage=e=>{const d=JSON.parse(e.data);if(d.id&&m.has(d.id)){m.get(d.id)(d);m.delete(d.id);}};
 const send=(method,params={})=>new Promise((r,j)=>{const i=++id;m.set(i,d=>d.error?j(new Error(JSON.stringify(d.error))):r(d.result));ws.send(JSON.stringify({id:i,method,params}));});
 const ev=async x=>{const r=await send('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw new Error(JSON.stringify(r.exceptionDetails).slice(0,900));return r.result.value;};
 const size=(w,h,s=1)=>send('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:s,mobile:false});
 const shot=async(f,full)=>{const r=await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:!!full});fs.writeFileSync(f,Buffer.from(r.data,'base64'));};
 await send('Page.enable');
 return {send,ev,size,shot,close:async()=>{try{await send('Browser.close');}catch{} p.kill();}};
}
export const sleep=ms=>new Promise(r=>setTimeout(r,ms));
