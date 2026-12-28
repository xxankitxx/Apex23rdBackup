// Auditor "page" (28 Dec): one page load, pictures at several sizes, measures per size. Based on research/ui30/rig/shot.mjs.
//   node shot2.mjs --url "http://127.0.0.1:8885/?scenario=held_win" --sizes 1366x768,1536x830 --wait 8 --out DIR/name [--port 0] [--work DIR] [--now]
import {spawn,execFileSync} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const HERE=path.dirname(fileURLToPath(import.meta.url));
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];},has=k=>process.argv.includes('--'+k);
const url=arg('url'),sizes=arg('sizes','1366x768,1536x830').split(',').map(s=>s.split('x').map(Number));
const out=path.resolve(arg('out',path.join(HERE,'run','shot'))),sleep=ms=>new Promise(r=>setTimeout(r,ms));
fs.mkdirSync(path.dirname(out),{recursive:true});
const profile=path.join(arg('work',path.join(HERE,'run')),'chrome_'+process.pid);fs.mkdirSync(profile,{recursive:true});
const [W0,H0]=sizes[0];
const chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port='+arg('port','0'),'--user-data-dir='+path.resolve(profile),
  `--window-size=${W0},${H0}`,'--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--mute-audio','--hide-scrollbars','about:blank'],{stdio:'ignore'});
let ws,n=0;const wait=new Map(),errors=[],net=[];
const send=(method,params={})=>new Promise((ok,no)=>{const id=++n;wait.set(id,[ok,no]);ws.send(JSON.stringify({id,method,params}));});
const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
const MEASURE=`(()=>{
const vw=innerWidth,vh=innerHeight,res={vw,vh,docW:document.documentElement.scrollWidth,docH:document.documentElement.scrollHeight,small:[],cut:[],overlap:[],texts:{}};
const path=e=>{const p=[];for(let x=e;x&&x!==document.body&&p.length<4;x=x.parentElement)p.unshift(x.id?'#'+x.id:x.tagName.toLowerCase()+(x.classList.length?'.'+[...x.classList].slice(0,2).join('.'):''));return p.join(' > ');};
const shown=e=>{for(let x=e;x&&x!==document.documentElement;x=x.parentElement){const s=getComputedStyle(x);if(s.display==='none'||s.visibility==='hidden'||+s.opacity===0)return false;if(x.tagName==='DETAILS'&&!x.open&&!(e.closest('summary')&&e.closest('summary').parentElement===x))return false;}return true;};
const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),leaf=[];let nd;const seenSmall=new Set();
while(nd=tw.nextNode()){const t=nd.nodeValue.replace(/\\s+/g,' ').trim();if(!t)continue;const e=nd.parentElement;if(!e||/^(SCRIPT|STYLE|NOSCRIPT|OPTION|TITLE)$/.test(e.tagName))continue;
 const rg=document.createRange();rg.selectNodeContents(nd);const r=rg.getBoundingClientRect();if(!(r.width>0&&r.height>0))continue;if(!shown(e))continue;
 const inView=r.bottom>0&&r.top<vh&&r.right>0&&r.left<vw;const fs=parseFloat(getComputedStyle(e).fontSize);
 if(fs<11.95){const k=path(e)+'|'+fs;if(!seenSmall.has(k)){seenSmall.add(k);res.small.push({px:+fs.toFixed(2),inView,text:t.slice(0,50),at:path(e)});}}
 if(inView)leaf.push({e,t:t.slice(0,40),r:{l:r.left,t:r.top,r:r.right,b:r.bottom}});}
for(const e of document.querySelectorAll('body *')){const r=e.getBoundingClientRect();if(!(r.width>0&&r.height>0)||r.bottom<=0||r.top>=vh)continue;const s=getComputedStyle(e);
 const hidX=s.overflowX==='hidden'||s.overflowX==='clip'||s.textOverflow==='ellipsis',hidY=s.overflowY==='hidden'||s.overflowY==='clip';
 if(!e.innerText||!e.innerText.trim())continue;
 if((hidX&&e.scrollWidth>e.clientWidth+1)||(hidY&&e.scrollHeight>e.clientHeight+2&&e.clientHeight>0)){if(!shown(e))continue;res.cut.push({at:path(e),text:e.innerText.trim().replace(/\\s+/g,' ').slice(0,70),sw:e.scrollWidth,cw:e.clientWidth,sh:e.scrollHeight,ch:e.clientHeight});}
 if(r.right>vw+1&&s.position!=='fixed'&&e.children.length===0&&shown(e))res.cut.push({at:path(e),text:e.innerText.trim().slice(0,50),offRight:Math.round(r.right-vw)});}
// which leaf texts are really painted on top (not covered): elementFromPoint at the middle
for(let i=0;i<leaf.length&&res.overlap.length<25;i++){const a=leaf[i];for(let j=i+1;j<leaf.length;j++){const b=leaf[j];if(a.e===b.e||a.e.contains(b.e)||b.e.contains(a.e))continue;
 const w=Math.min(a.r.r,b.r.r)-Math.max(a.r.l,b.r.l),h=Math.min(a.r.b,b.r.b)-Math.max(a.r.t,b.r.t);if(w>2&&h>3){res.overlap.push({a:a.t,aAt:path(a.e),b:b.t,bAt:path(b.e),w:Math.round(w),h:Math.round(h)});if(res.overlap.length>=25)break;}}}
for(const id of ['mode','spot','spotsub','hdrange','vix','vixsub','vixchg','clock','phase','clocksub','caplabel','cap','daypnl','health','feed','strip','stale','laptopalert','tradeflash','liveCard','liveTiles','liveSmall','sessionTrades','tstats','lights','oneRemark','liveAccounts','peerBooks']){const e=document.getElementById(id);res.texts[id]=!e?'NOT IN PAGE':e.getClientRects().length?(e.innerText||'').replace(/\\s+/g,' ').trim().slice(0,1500):'HIDDEN: '+(e.textContent||'').replace(/\\s+/g,' ').trim().slice(0,200);}
const hd=document.querySelector('header');res.texts.header=hd?(hd.innerText||'').replace(/\\s+/g,' ').trim().slice(0,600):'NO HEADER';
res.links=[...document.querySelectorAll('header a, header button, header select')].map(a=>({t:(a.innerText||a.value||'').trim().slice(0,30),shown:!!a.getClientRects().length&&getComputedStyle(a).visibility!=='hidden',x:Math.round(a.getBoundingClientRect().left),w:Math.round(a.getBoundingClientRect().width)}));
res.firstFold=(()=>{const f=document.getElementById('folds');return f?Math.round(f.getBoundingClientRect().top):null;})();
res.cardBox=(()=>{const f=document.getElementById('liveCard');if(!f)return null;const r=f.getBoundingClientRect();return [Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)];})();
return res;})()`;
let code=0;
try{
  const f=path.join(profile,'DevToolsActivePort');let port;
  for(let i=0;i<300&&!port;i++){await sleep(100);try{port=fs.readFileSync(f,'utf8').split('\n')[0].trim();}catch{}}
  if(!port)throw Error('Chrome did not start');
  const page=(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page');
  ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id);wait.delete(d.id);d.error?b(Error(d.error.message)):a(d.result);}
    else if(d.method==='Runtime.exceptionThrown')errors.push('EXCEPTION '+(d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text)+' @'+(d.params.exceptionDetails.url||'')+':'+d.params.exceptionDetails.lineNumber);
    else if(d.method==='Runtime.consoleAPICalled'&&(d.params.type==='error'||d.params.type==='warning'))errors.push('console.'+d.params.type+': '+d.params.args.map(a=>a.value??a.description).join(' ').slice(0,300));
    else if(d.method==='Log.entryAdded'&&(d.params.entry.level==='error'||d.params.entry.level==='warning'))errors.push('log.'+d.params.entry.level+': '+d.params.entry.text.slice(0,200)+' '+(d.params.entry.url||''));
    else if(d.method==='Network.responseReceived'&&d.params.response.status>=400)net.push(d.params.response.status+' '+d.params.response.url);
    else if(d.method==='Network.loadingFailed'&&!d.params.canceled)net.push('FAILED '+d.params.errorText+' '+d.params.requestId);};
  await send('Runtime.enable');await send('Page.enable');await send('Log.enable');await send('Network.enable');
  await send('Emulation.setDeviceMetricsOverride',{width:W0,height:H0,deviceScaleFactor:1,mobile:false});
  if(arg('init-file'))await send('Page.addScriptToEvaluateOnNewDocument',{source:fs.readFileSync(arg('init-file'),'utf8')});
  await send('Page.navigate',{url});
  let bad='';for(let i=0;i<900;i++){await sleep(100);try{const st=await js('document.readyState!=="complete"||location.href==="about:blank"?0:window.__rig?1:2');if(st===1)break;if(st===2)bad=await js('document.body.innerText');}catch{}if(bad)throw Error('page not served: '+bad);}
  while(!has('now')&&!await js('window.__rig.ready!==false'))await sleep(200);
  const opened=Date.now();
  for(const mom of arg('moments',arg('wait','8')).split(',').map(Number)){
   await sleep(Math.max(0,opened+mom*1000-Date.now()));
   for(const [W,H] of sizes){
    await send('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:false});await sleep(1800);
    const r=await send('Page.captureScreenshot',{format:'png'});const file=`${out}_m${mom}_${W}x${H}.png`;fs.writeFileSync(file,Buffer.from(r.data,'base64'));
    const m=await js(MEASURE);m.secondsAfterReady=+((Date.now()-opened)/1000).toFixed(1);fs.writeFileSync(`${out}_m${mom}_${W}x${H}.json`,JSON.stringify(m,null,1));
    console.log(`picture ${file}  small-in-view ${m.small.filter(s=>s.inView).length} (all shown ${m.small.length})  cut ${m.cut.length}  overlap ${m.overlap.length}  docW ${m.docW}/${m.vw}  card ${m.cardBox}  folds at ${m.firstFold}`);
    console.log('  header: '+m.texts.header);console.log('  daypnl: '+m.texts.daypnl+' | cap: '+m.texts.cap+' | health: '+m.texts.health);
   }
  }
  if(arg('reload')){      // a plain reload (F5): the running scenario goes on without the fast minutes
    await send('Page.navigate',{url:new URL('/',url).href});
    for(let i=0;i<300;i++){await sleep(100);try{if(await js('document.readyState==="complete"&&!!window.__rig'))break;}catch{}}
    for(const mom of arg('reload').split(',').map(Number)){const t0=Date.now();await sleep(mom*1000);
      for(const [W,H] of sizes){await send('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:false});await sleep(900);
        const r=await send('Page.captureScreenshot',{format:'png'});const file=`${out}_reload${mom}_${W}x${H}.png`;fs.writeFileSync(file,Buffer.from(r.data,'base64'));
        const m=await js(MEASURE);fs.writeFileSync(`${out}_reload${mom}_${W}x${H}.json`,JSON.stringify(m,null,1));
        console.log(`picture ${file}`);console.log('  card: '+m.texts.liveCard.slice(0,420));console.log('  tiles: '+m.texts.liveTiles.slice(0,260)+' | health: '+m.texts.health+' | stale: '+m.texts.stale.slice(0,80));}}
  }
  if(arg('eval'))console.log('eval',JSON.stringify(await js(arg('eval')),null,1));
  if(arg('eval-file')){const r=await js(fs.readFileSync(arg('eval-file'),'utf8'));fs.writeFileSync(out+'_eval.json',JSON.stringify(r,null,1));console.log('eval-file ->',out+'_eval.json');const r2=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(out+'_after_eval.png',Buffer.from(r2.data,'base64'));}
  console.log('page errors:',JSON.stringify([...new Set(errors)].slice(0,20),null,1));
  console.log('network >=400 / failed:',JSON.stringify([...new Set(net)].slice(0,20)));
}catch(e){console.log('FAILED',e.stack);code=1;}
try{await Promise.race([send('Browser.close'),sleep(1500)]);}catch{}
await sleep(400);
try{execFileSync('powershell',['-NoProfile','-Command',`Get-CimInstance Win32_Process | ? {$_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'chrome_${process.pid}(\\D|$)'} | % {Stop-Process -Id $_.ProcessId -Force -EA 0}`],{stdio:'ignore',timeout:30000});}catch{}
chrome.kill();await sleep(300);try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:8,retryDelay:250});}catch{}
process.exit(code);
