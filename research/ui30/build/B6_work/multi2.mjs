// node multi.mjs SCENARIO OUTPREFIX "1366x768,1920x1080" [--open] [--before "JS"] [--nofull] : one page, several sizes, measured and pictured
import {spawn} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';
const [,,sc,pre,sizes,...rest]=process.argv,arg=k=>{const i=rest.indexOf('--'+k);return i<0?null:rest[i+1];},has=k=>rest.includes('--'+k);
const here='D:/ApexOptions/research/ui30/build/B6_work',sleep=ms=>new Promise(r=>setTimeout(r,ms));
const profile=path.join(here,'chrome_m_'+process.pid);fs.mkdirSync(profile,{recursive:true});
const chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=0','--user-data-dir='+profile,'--window-size=1366,768','--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--mute-audio','--hide-scrollbars','about:blank'],{stdio:'ignore'});
let ws,n=0;const wait=new Map(),errors=[];
const send=(method,params={})=>new Promise((ok,no)=>{const id=++n;wait.set(id,[ok,no]);ws.send(JSON.stringify({id,method,params}));});
const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
try{
  let port;for(let i=0;i<300&&!port;i++){await sleep(100);try{port=fs.readFileSync(path.join(profile,'DevToolsActivePort'),'utf8').split('\n')[0].trim();}catch{}}
  const page=(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page');
  ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id);wait.delete(d.id);d.error?b(Error(d.error.message)):a(d.result);}
    else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text);
    else if(d.method==='Runtime.consoleAPICalled'&&['error','warning'].includes(d.params.type))errors.push(d.params.type+': '+d.params.args.map(a=>a.value??a.description).join(' '));};
  await send('Runtime.enable');await send('Page.enable');
  const [W0,H0]=sizes.split(',')[0].split('x').map(Number);
  await send('Emulation.setDeviceMetricsOverride',{width:W0,height:H0,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:/^http/.test(sc)?sc:'http://127.0.0.1:8846/?scenario='+sc});
  for(let i=0;i<1500;i++){await sleep(200);try{if(await js('document.readyState==="complete"&&!!(window.__rig?window.__rig.ready!==false:document.getElementById("sampleTag"))'))break;}catch{}}
  await sleep(Number(arg('wait')||10)*1000);
  const M=fs.readFileSync(here+'/measure.js','utf8');
  for(const sz of sizes.split(',')){const [W,H]=sz.split('x').map(Number);
    await send('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:false});await sleep(600);
    if(has('open'))await js(`document.querySelectorAll('details.fold').forEach(d=>d.open=true)`);
    if(arg('before'))console.log('eval',JSON.stringify(await js(arg('before'))));
    await sleep(1500);console.log(sz,JSON.stringify(await js(M)));
    const f=`${here}/${pre}_${W}.png`;let p={format:'png'};
    if(!has('nofull')){const h=await js('Math.min(14000,document.documentElement.scrollHeight)');p.clip={x:0,y:0,width:W,height:h,scale:1};p.captureBeyondViewport=true;}
    for(let i=0;i<4;i++){try{const r=await send('Page.captureScreenshot',p);fs.writeFileSync(f,Buffer.from(r.data,'base64'));break;}catch(e){await sleep(700);if(i===3)console.log('no picture',e.message);}}
  }
  console.log('errors',errors.length,[...new Set(errors)].slice(0,8).map(x=>x.slice(0,300)));
}catch(e){console.log('FAILED',e.stack);}
finally{try{await send('Browser.close');}catch{}setTimeout(()=>{chrome.kill();try{fs.rmSync(profile,{recursive:true,force:true});}catch{}process.exit(0);},800);}
