// Opens the test server's page in headless Chrome, takes pictures, prints texts, and watches every panel ten times a second.
//   node shot.mjs --url "http://127.0.0.1:8801/?scenario=held_win" --size 1536x864 --wait 6 --out DIR/name
//        [--full] [--crop "#insights"] [--text "#a,#b"] [--watch 30 --watch-out FILE.json] [--panels "CSS"] [--eval "JS"] [--shots 5,20] [--scroll 900] [--port 9801]
import {spawn,execFileSync} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const HERE='D:/ApexOptions/research/ui30/rig';
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];},has=k=>process.argv.includes('--'+k);
const url=arg('url','http://127.0.0.1:8801/?scenario=held_win'),[W,H]=arg('size','1536x864').split('x').map(Number);
const out=path.resolve(arg('out',path.join(HERE,'run','shot'))),sleep=ms=>new Promise(r=>setTimeout(r,ms));
fs.mkdirSync(path.dirname(out),{recursive:true});
const profile=path.join(arg('work',path.join(HERE,'run')),'chrome_'+process.pid);fs.mkdirSync(profile,{recursive:true});
const chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port='+arg('port','0'),'--user-data-dir='+path.resolve(profile),
  `--window-size=${W},${H}`,'--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--mute-audio','--hide-scrollbars','about:blank'],{stdio:'ignore'});
let ws,n=0;const wait=new Map(),errors=[];
const send=(method,params={})=>new Promise((ok,no)=>{const id=++n;wait.set(id,[ok,no]);ws.send(JSON.stringify({id,method,params}));});
const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
async function shot(file,o={}){
  let p={format:'png'};
  if(o.crop){const b=await js(`(()=>{const e=document.querySelector(${JSON.stringify(o.crop)});if(!e)return null;const r=e.getBoundingClientRect();return [r.left+scrollX,r.top+scrollY,r.width,r.height]})()`);
    if(!b||!(b[2]>0&&b[3]>0)){console.log('NOT ON SCREEN:',o.crop);return;}p.clip={x:b[0],y:b[1],width:b[2],height:Math.min(b[3],8000),scale:1};p.captureBeyondViewport=true;}
  else if(o.full){const h=await js('Math.min(12000,document.documentElement.scrollHeight)');p.clip={x:0,y:0,width:W,height:h,scale:1};p.captureBeyondViewport=true;}
  let r;for(let i=0;i<4&&!r;i++){try{r=await send('Page.captureScreenshot',p);}catch(e){if(i===3)throw e;await sleep(700);}}
  fs.writeFileSync(file,Buffer.from(r.data,'base64'));console.log('picture',file);
}
// Runs inside the page every 100 ms. A panel = an element with an id, or section/article/.panel/.card, at least 60x18 px once.
const WATCH=(sel,ms)=>`new Promise(done=>{const log=[],last=new Map(),t0=performance.now(),sel=${JSON.stringify(sel)};let samples=0,gapMax=0,prev=t0;
const name=e=>e.id?'#'+e.id:(()=>{const p=e.parentElement?.closest('[id]');const c=[...e.classList].slice(0,2).join('.');const all=p?[...p.querySelectorAll(e.tagName)]:[];return (p?'#'+p.id+' ':'')+e.tagName.toLowerCase()+(c?'.'+c:'')+'['+all.indexOf(e)+']';})();
const grey=e=>{let o=1,g=0;for(let x=e;x&&x!==document.documentElement;x=x.parentElement){const s=getComputedStyle(x);o*=+s.opacity;const m=/(grayscale|saturate|brightness)\\(([\\d.]+)(%?)\\)/g.exec(s.filter);if(m){const v=m[2]/(m[3]?100:1);if(m[1]==='grayscale')g=Math.max(g,v);else if(v<1)g=Math.max(g,1-v);}}return o<.75?'faded '+o.toFixed(2):g>.2?'greyed '+g.toFixed(2):'';};
const names=new WeakMap(),nm=e=>{let x=names.get(e);if(!x)names.set(e,x=name(e));return x;};let redraws=0;
const look=()=>{const now=performance.now();gapMax=Math.max(gapMax,now-prev);prev=now;samples++;const t=+((now-t0)/1000).toFixed(1),seen=new Set();
 for(const e of document.querySelectorAll(sel)){const r=e.getBoundingClientRect(),st=getComputedStyle(e),vis=r.width>0&&r.height>0&&st.visibility!=='hidden',who=nm(e);if(seen.has(who)||!last.has(who)&&vis&&(r.width<60||r.height<18))continue;seen.add(who);
  const text=vis?(e.innerText||'').trim():'';const v={e,hidden:!vis,empty:vis&&!text&&!e.querySelector('canvas,svg,img'),grey:vis?grey(e):'',h:Math.round(r.height)};const o=last.get(who);
  if(o){if(o.e!==e)redraws++;                       // a new element in the same place, in the same tenth of a second: a redraw, nothing the eye loses
   if(o.hidden!==v.hidden)log.push([t,who,v.hidden?'VANISHED':'APPEARED',v.hidden?o.h+' px':v.h+' px']);
   else if(!v.hidden){if(o.empty!==v.empty)log.push([t,who,v.empty?'EMPTIED':'FILLED','']);if(!o.grey!==!v.grey)log.push([t,who,v.grey?'GREYED':'UNGREYED',v.grey||'']);if(Math.abs(o.h-v.h)>2)log.push([t,who,'HEIGHT',o.h+' -> '+v.h]);}}
  else if(samples>1&&!v.hidden)log.push([t,who,'APPEARED',v.h+' px']);
  last.set(who,v);}
 for(const [who,o] of last)if(!seen.has(who)){if(!o.hidden)log.push([t,who,'VANISHED',o.h+' px']);last.delete(who);}
 if(now-t0>=${ms}){clearInterval(k);const still=[];for(const [who,o] of last)still.push([who,o.hidden?'hidden':o.empty?'empty':o.grey||'ok',o.h]);done({seconds:${ms/1000},samples,redraws,longest_gap_ms:Math.round(gapMax),events:log,at_end:still});}};
const k=setInterval(look,100);look();})`;
let code=0;
try{
  const f=path.join(profile,'DevToolsActivePort');let port;
  for(let i=0;i<600&&!port;i++){await sleep(100);try{port=fs.readFileSync(f,'utf8').split('\n')[0].trim();}catch{}if(!port&&+arg('port','0')>0){try{await (await fetch('http://127.0.0.1:'+arg('port')+'/json/version')).json();port=arg('port');}catch{}}}
  if(!port)throw Error('Chrome did not start');
  const page=(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page');
  ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id);wait.delete(d.id);d.error?b(Error(d.error.message)):a(d.result);}
    else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text);
    else if(d.method==='Runtime.consoleAPICalled'&&d.params.type==='error')errors.push('console: '+d.params.args.map(a=>a.value??a.description).join(' '));};
  await send('Runtime.enable');await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url});
  let bad='';for(let i=0;i<900;i++){await sleep(100);try{const st=await js('document.readyState!=="complete"||location.href==="about:blank"?0:window.__rig?1:2');if(st===1)break;if(st===2)bad=await js('document.body.innerText');}catch{}if(bad)throw Error('page not served: '+bad);}
  while(!has('now')&&!await js('window.__rig.ready!==false'))await sleep(200);      // the server is still running the minutes before
  const opened=Date.now(),at=s=>sleep(Math.max(0,opened+s*1000-Date.now()));
  await at(Number(arg('wait','6')));
  if(arg('scroll'))await js(`scrollTo(0,${Number(arg('scroll'))})`),await sleep(400);
  if(arg('eval'))console.log('eval',JSON.stringify(await js(arg('eval')),null,1));
  const extra=arg('shots','').split(',').filter(Boolean).map(Number);
  const jobs=[(async()=>{await shot(out+'.png',{full:has('full'),crop:arg('crop')});for(const s of extra){await at(s);await shot(`${out}_${s}s.png`,{full:has('full'),crop:arg('crop')});}})()];
  if(arg('watch')){
    const sel=arg('panels','section,article,aside,.panel,.card,[id]:not(script):not(style):not(option):not(path):not(g)');
    jobs.push(js(WATCH(sel,Number(arg('watch'))*1000)).then(r=>{
      const file=arg('watch-out',out+'_watch.json');fs.writeFileSync(file,JSON.stringify(r,null,1));
      const big=r.events.filter(e=>e[2]!=='HEIGHT'),count={};for(const e of r.events)count[e[1]+' '+e[2]]=(count[e[1]+' '+e[2]]||0)+1;
      console.log(`watched ${r.seconds} s, ${r.samples} samples, ${r.redraws} redraws in place, longest gap ${r.longest_gap_ms} ms: ${big.length} appear/vanish/empty/grey events, ${r.events.length-big.length} height changes -> ${file}`);
      for(const [k,v] of Object.entries(count).sort((a,b)=>b[1]-a[1]).slice(0,Number(arg('top','40'))))console.log(String(v).padStart(5),k);
    }));
  }
  if(arg('watch-eval'))jobs.push(js(arg('watch-eval')).then(r=>console.log('during the watch',JSON.stringify(r,null,1))));
  await Promise.all(jobs);
  for(const s of arg('text','').split(',').filter(Boolean))console.log(s,'=>',JSON.stringify(await js(`(()=>{const e=document.querySelector(${JSON.stringify(s)});return !e?'NOT IN PAGE':e.getClientRects().length?e.innerText:'HIDDEN: '+e.textContent.trim()})()`)));
  if(errors.length)console.log('page errors:',[...new Set(errors)].slice(0,10));
}catch(e){console.log('FAILED',e.stack);code=1;}
try{await Promise.race([send('Browser.close'),sleep(1500)]);}catch{}
await sleep(400);
// Windows can leave Chrome's own helpers behind: stop every process that uses this picture's private folder, and no other.
try{execFileSync('powershell',['-NoProfile','-Command',`Get-CimInstance Win32_Process | ? {$_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'chrome_${process.pid}(\\D|$)'} | % {Stop-Process -Id $_.ProcessId -Force -EA 0}`],{stdio:'ignore',timeout:30000});}catch{}
chrome.kill();await sleep(300);try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:8,retryDelay:250});}catch{}
process.exit(code);
