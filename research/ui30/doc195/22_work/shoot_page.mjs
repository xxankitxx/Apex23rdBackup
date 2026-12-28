// The real page on the rig, one headless Chrome (port 8872, own profile). node shoot_page.mjs "http://127.0.0.1:8922/?scenario=held_win" name [sizes] [wait s]
import {spawn} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const HERE=path.dirname(fileURLToPath(import.meta.url)),[url,name,sizes='1366x768,1920x1080',wait0='8']=process.argv.slice(2),out=path.join(HERE,'shots_page');fs.mkdirSync(out,{recursive:true});
const profile=path.join(HERE,'chrome_profile');fs.rmSync(profile,{recursive:true,force:true});fs.mkdirSync(profile,{recursive:true});
const chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=8872','--user-data-dir='+profile,'--window-size=1366,768','--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--mute-audio','--hide-scrollbars','about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));let ws,n=0;const wait=new Map(),errors=[];
const send=(method,params={})=>new Promise((a,b)=>{const id=++n;wait.set(id,[a,b]);ws.send(JSON.stringify({id,method,params}));});
const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
const say=(...a)=>console.log(new Date().toTimeString().slice(0,8),...a);
const shot=async f=>{let r;for(let i=0;i<4&&!r;i++){try{r=await send('Page.captureScreenshot',{format:'png'});}catch(e){if(i===3)throw e;await sleep(700);}}fs.writeFileSync(path.join(out,f+'.png'),Buffer.from(r.data,'base64'));say('picture',f);};
const EV=fs.readFileSync(path.join(HERE,'page_eval.js'),'utf8');
try{
  let tab;for(let i=0;i<600&&!tab;i++){await sleep(100);try{tab=(await (await fetch('http://127.0.0.1:8872/json')).json()).find(x=>x.type==='page');}catch{}}
  if(!tab)throw Error('Chrome did not start');
  ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id);wait.delete(d.id);d.error?b(Error(d.error.message)):a(d.result);}else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description);else if(d.method==='Runtime.consoleAPICalled'&&d.params.type==='error')errors.push('console: '+d.params.args.map(a=>a.value??a.description).join(' '));};
  await send('Runtime.enable');await send('Page.enable');
  const list=sizes.split(',').map(s=>s.split('x').map(Number)),size=([w,h])=>send('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:1,mobile:false});
  await size(list[0]);await send('Page.navigate',{url});say('page asked for');
  for(let i=0;i<900;i++){await sleep(200);try{if(await js('document.readyState==="complete"&&!!window.__rig&&window.__rig.ready!==false'))break;}catch{}}
  say('ready');await sleep(1000*Number(wait0));
  for(const s of list){await size(s);await sleep(1600);const t=name+'_'+s[0];
    // on an overloaded laptop the rig stalls: wait up to a minute for a second with fresh levels, then take the picture whatever it is
    for(let i=0;i<240;i++){const v=await js(`(()=>{const v=window.ApexInsights?.view(),d=window.ApexLevelPicture?.view();return !!(d?.price&&d.age<4&&v?.state!=='old'&&v?.levels?.near);})()`);if(v)break;await sleep(250);}await shot(t);say(JSON.stringify(await js(EV)));
    // the fold with the full picture: open every fold around it, look at it in its place, close again
    const opened=await js(`(()=>{const e=document.getElementById('levelScene');if(!e)return 'no place for the full picture';const o=[];for(let p=e.parentElement;p;p=p.parentElement)if(p.tagName==='DETAILS'&&!p.open){p.open=true;o.push(p.id||p.className);}window.__o=o;return o.join(' > ')||'was open';})()`);
    await sleep(2500);await js(`document.getElementById('levelScene')?.closest('details')?.scrollIntoView({block:'start'})`);await js('scrollBy(0,-90)');await sleep(500);await shot(t+'_fold');
    say('fold',opened,JSON.stringify(await js(`(()=>{const e=document.getElementById('levelScene'),b=e?.getBoundingClientRect(),x=e?.innerText||'';return b&&{box:[b.left,b.top,b.width,b.height].map(Math.round),text:x,cut:[...e.querySelectorAll('*')].filter(q=>q.scrollWidth>q.clientWidth+1&&q.clientWidth&&getComputedStyle(q).overflow!=='visible').length};})()`)));
    await js('scrollTo(0,0)');}
  if(errors.length)say('ERRORS',[...new Set(errors)].slice(0,6));else say('no page errors');
}catch(e){say('FAILED',e.stack);}finally{try{await send('Browser.close');}catch{}await sleep(800);chrome.kill();await sleep(500);try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:5,retryDelay:200});}catch{}}
setTimeout(()=>process.exit(0),50);
