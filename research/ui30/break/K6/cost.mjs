// K6 part 4: what one page costs the browser's main thread. Two test servers (old page files on 9466, new on 8866), the same
// scenario, one Chrome (port 9866) with one window for each page, at the same time, so both meet the same load.
// Times are the thread's own processor time (Performance.enable timeDomain threadTicks; trace events' tdur), not the wall clock.
//   node cost.mjs SCENARIO MINUTES OUT.json [OLDPORT NEWPORT]
import {spawn,execFileSync} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const HERE=path.dirname(fileURLToPath(import.meta.url)),[,,SC,MIN,OUT,P0='9466',P1='8866']=process.argv;
const profile=path.join(HERE,'run','chrome_k6_'+process.pid);fs.mkdirSync(profile,{recursive:true});
const sleep=ms=>new Promise(r=>setTimeout(r,ms)),log=(...a)=>console.log(new Date().toTimeString().slice(0,8),...a);
const chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=9866','--user-data-dir='+profile,'--window-size=1536,864','--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding','--disable-background-timer-throttling','--mute-audio','--hide-scrollbars','--js-flags=--expose-gc','--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1','about:blank'],{stdio:'ignore'});
const COUNT=`(()=>{const T=window.__t={iv:new Map(),to:0,made:0,raf:0};const si=setInterval,ci=clearInterval,st=setTimeout;
window.setInterval=(f,ms,...a)=>{const id=si(f,ms,...a);T.iv.set(id,ms);return id;};window.clearInterval=id=>{T.iv.delete(id);ci(id);};
window.setTimeout=(f,ms,...a)=>{T.made++;return st(f,ms,...a);};const W=window.WebSocket;T.msg=0;window.WebSocket=class extends W{constructor(...a){super(...a);this.addEventListener('message',e=>{if(typeof e.data==='string'&&e.data.length>5000)T.msg++;});}};
new PerformanceObserver(l=>{for(const e of l.getEntries())(T.long=T.long||[]).push([Math.round(e.startTime),Math.round(e.duration)]);}).observe({type:'longtask',buffered:true});})()`;
function session(url){let ws,n=0;const wait=new Map(),ev=[];return new Promise((ok,no)=>{ws=new WebSocket(url);ws.onerror=no;ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id);wait.delete(d.id);d.error?b(Error(d.error.message)):a(d.result);}else for(const f of ev)f(d);};
  ws.onopen=()=>ok({on:f=>ev.push(f),send:(method,params={})=>new Promise((a,b)=>{const id=++n;wait.set(id,[a,b]);ws.send(JSON.stringify({id,method,params}));})});});}
const res={};
try{
  let v;for(let i=0;i<600&&!v;i++){await sleep(100);try{v=await (await fetch('http://127.0.0.1:9866/json/version')).json();}catch{}}
  const B=await session(v.webSocketDebuggerUrl),pages=[];
  for(const [tag,port] of [['old',P0],['new',P1]]){
    const {targetId}=await B.send('Target.createTarget',{url:'about:blank',newWindow:true});
    const t=(await (await fetch('http://127.0.0.1:9866/json')).json()).find(x=>x.id===targetId),S=await session(t.webSocketDebuggerUrl);
    S.tag=tag;S.js=async e=>{const r=await S.send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description);return r.result.value;};
    S.errors=[];S.on(d=>{if(d.method==='Runtime.exceptionThrown')S.errors.push((d.params.exceptionDetails.exception?.description||'').slice(0,200));});
    await S.send('Runtime.enable');await S.send('Page.enable');await S.send('Performance.enable',{timeDomain:'threadTicks'});
    await S.send('Emulation.setDeviceMetricsOverride',{width:1536,height:864,deviceScaleFactor:1,mobile:false});await S.send('Emulation.setFocusEmulationEnabled',{enabled:true});
    await S.send('Page.addScriptToEvaluateOnNewDocument',{source:COUNT});
    await S.send('Page.navigate',{url:`http://127.0.0.1:${port}/?scenario=${SC}`});pages.push(S);res[tag]=[];}
  for(const S of pages)for(let i=0;i<1500;i++){await sleep(200);try{if(await S.js('document.readyState==="complete"&&!!window.__rig&&window.__rig.ready!==false'))break;}catch{}}
  log('both pages ready');const t0=Date.now();
  const read=async S=>{await S.send('HeapProfiler.collectGarbage').catch(()=>{});const m=Object.fromEntries((await S.send('Performance.getMetrics')).metrics.map(x=>[x.name,x.value]));
    const p=await S.js(`({msg:__t.msg,iv:[...__t.iv.values()],made:__t.made,vis:document.visibilityState,all:document.querySelectorAll('*').length,long:(__t.long||[]).length,longMax:Math.max(0,...(__t.long||[]).map(x=>x[1]))})`);
    return {s:Math.round((Date.now()-t0)/1000),pub:p.msg,task:m.TaskDuration,script:m.ScriptDuration,layout:m.LayoutDuration,style:m.RecalcStyleDuration,layouts:m.LayoutCount,styles:m.RecalcStyleCount,heapMB:+(m.JSHeapUsedSize/1048576).toFixed(1),listeners:m.JSEventListeners,nodes:m.Nodes,elements:p.all,intervals:p.iv.length,ivs:p.iv.sort((a,b)=>a-b).join(','),timeouts:p.made,vis:p.vis,longWall:p.long,longWallMax:p.longMax};};
  await sleep(20000);for(const S of pages)res[S.tag].push(await read(S));
  const trace=async S=>{const E=[];let done;const fin=new Promise(r=>done=r),h=d=>{if(d.method==='Tracing.dataCollected')E.push(...d.params.value);if(d.method==='Tracing.tracingComplete')done();};S.on(h);
    await S.send('Tracing.start',{transferMode:'ReportEvents',traceConfig:{includedCategories:['toplevel','devtools.timeline','disabled-by-default-devtools.timeline'],excludedCategories:['*']}}).catch(e=>log('trace',e.message));return async()=>{await S.send('Tracing.end').catch(()=>{});await Promise.race([fin,sleep(20000)]);return E;};};
  while(Date.now()-t0<MIN*60000){
    await sleep(Math.min(60000,Math.max(0,MIN*60000-(Date.now()-t0))));
    for(const S of pages){const r=await read(S);res[S.tag].push(r);const a=res[S.tag][0],n=r.pub-a.pub||1;log(S.tag,r.s+'s',r.pub,'publications · processor ms a publication: task',((r.task-a.task)*1000/n).toFixed(1),'script',((r.script-a.script)*1000/n).toFixed(1),'layout',((r.layout-a.layout)*1000/n).toFixed(1),'style',((r.style-a.style)*1000/n).toFixed(1),'· heap',r.heapMB,'· listeners',r.listeners,'· elements',r.elements,'nodes',r.nodes,'· intervals',r.intervals,'· timeouts',r.timeouts,r.vis,'· wall long tasks',r.longWall,'max',r.longWallMax);}
  }
  for(const S of pages){res[S.tag+'_errors']=S.errors;const r=await S.send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(OUT.replace(/\.json$/,'')+'_'+S.tag+'.png',Buffer.from(r.data,'base64'));}
  // the trace: one browser session, both renderers, 40 s
  const E=[];let fin;const done=new Promise(r=>fin=r);B.on(d=>{if(d.method==='Tracing.dataCollected')E.push(...d.params.value);if(d.method==='Tracing.tracingComplete')fin();});
  const k0=await Promise.all(pages.map(S=>S.js('__t.msg')));
  await B.send('Tracing.start',{transferMode:'ReportEvents',traceConfig:{includedCategories:['toplevel','devtools.timeline'],excludedCategories:['*']}});await sleep(40000);
  const k1=await Promise.all(pages.map(S=>S.js('__t.msg')));await B.send('Tracing.end');await Promise.race([done,sleep(60000)]);
  const urls=new Map();for(const e of E)if(e.args?.data?.url&&/127\.0\.0\.1:/.test(e.args.data.url))urls.set(e.pid,urls.get(e.pid)||(/127\.0\.0\.1:(\d+)/.exec(e.args.data.url)[1]));
  const main=new Map();for(const e of E)if(e.name==='thread_name'&&e.args?.name==='CrRendererMain')main.set(e.pid,e.tid);
  for(const [pid,port] of urls){const tag=port===P0?'old':'new',i=tag==='old'?0:1,T=E.filter(e=>e.pid===pid&&e.tid===main.get(pid)&&/RunTask$/.test(e.name)&&e.ph==='X').map(e=>(e.tdur||0)/1000).sort((a,b)=>b-a),n=k1[i]-k0[i];
    res[tag+'_trace']={publications:n,tasks:T.length,cpu_ms_a_publication:+(T.reduce((a,b)=>a+b,0)/n).toFixed(1),longest_cpu_ms:T.slice(0,6).map(x=>+x.toFixed(1)),over50:T.filter(x=>x>50).length,over100:T.filter(x=>x>100).length};log(tag,JSON.stringify(res[tag+'_trace']));}
  fs.writeFileSync(OUT,JSON.stringify(res,null,1));log('errors',JSON.stringify([res.old_errors,res.new_errors]));
  try{await Promise.race([B.send('Browser.close'),sleep(1500)]);}catch{}
}catch(e){log('FAILED',e.stack);fs.writeFileSync(OUT,JSON.stringify(res,null,1));}
await sleep(500);
try{execFileSync('powershell',['-NoProfile','-Command',`Get-CimInstance Win32_Process | ? {$_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'chrome_k6_${process.pid}(\\D|$)'} | % {Stop-Process -Id $_.ProcessId -Force -EA 0}`],{stdio:'ignore',timeout:30000});}catch{}
chrome.kill();await sleep(300);try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:8,retryDelay:250});}catch{}
process.exit(0);
