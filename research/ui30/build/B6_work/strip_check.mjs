// node strip_check.mjs SCENE "1280x800,1366x768,1920x1080,2560x1440" [seconds to wait] : the strip under the header, measured with element rectangles
import {spawn} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';
const [,,sc,sizes,wait0,pre]=process.argv,here='D:/ApexOptions/research/ui30/build/B6_work',sleep=ms=>new Promise(r=>setTimeout(r,ms));
const profile=path.join(here,'chrome_s_'+process.pid);fs.mkdirSync(profile,{recursive:true});
const chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=0','--user-data-dir='+profile,'--window-size=1366,768','--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--mute-audio','--hide-scrollbars','about:blank'],{stdio:'ignore'});
let ws,n=0;const waiting=new Map(),errors=[];
const send=(method,params={})=>new Promise((ok,no)=>{const id=++n;waiting.set(id,[ok,no]);ws.send(JSON.stringify({id,method,params}));});
const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
const LOOK=`(()=>{const $=i=>document.getElementById(i),R=n=>{const r=n.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom].map(x=>Math.round(x*10)/10);};
 const hit=(a,b)=>a[0]<b[2]&&b[0]<a[2]&&a[1]<b[3]&&b[1]<a[3];
 const words=(root)=>{const out=[],w=document.createTreeWalker(root,4);while(w.nextNode()){const t=w.currentNode;if(!t.data.trim()||!t.parentElement.checkVisibility())continue;const g=document.createRange();g.selectNodeContents(t);for(const r of g.getClientRects())if(r.width>0)out.push({t:t.data.trim().slice(0,40),r:[r.left,r.top,r.right,r.bottom]});}return out;};
 const top=words(document.querySelector('.bar-top')),card=R($('liveCard')),bad=[],o={strip:R($('strip')),bar:R(document.querySelector('header.bar')),card};
 const name=words($('liveCard')).slice(0,60);
 for(const i of ['stale','laptopalert','tradeflash']){const e=$(i);if(e.hidden){o[i]=null;continue;}const r=R(e);o[i]={r,text:[...(e.children.length?e.children:[e])].filter(x=>x.checkVisibility()).map(x=>x.textContent).join(' | ')};
  if(hit(r,card))bad.push(i+' over liveCard');for(const w of name)if(hit(r,w.r))bad.push(i+' over card text '+w.t);for(const w of top)if(hit(r,w.r))bad.push(i+' over header text '+w.t);
  if(e.scrollWidth>e.clientWidth||e.scrollHeight>e.clientHeight+1)bad.push(i+' cut '+e.scrollWidth+'>'+e.clientWidth+' '+e.scrollHeight+'>'+e.clientHeight);
  if(r[0]<0||r[2]>innerWidth)bad.push(i+' off the screen');
  const ws=words(e);for(const w of ws)if(w.r[0]<r[0]-.5||w.r[2]>r[2]+.5||w.r[1]<r[1]-1||w.r[3]>r[3]+1)bad.push(i+' text outside its box '+w.t);
  const lines=new Set(ws.map(w=>Math.round((w.r[1]+w.r[3])/2/8)));if(lines.size>1)bad.push(i+' '+lines.size+' lines');}
 if(o.stale&&o.tradeflash&&hit(o.stale.r,o.tradeflash.r))bad.push('they lie over each other');
 for(const q of ['stale','tradeflash'])if(o.laptopalert&&o[q]&&hit(o.laptopalert.r,o[q].r))bad.push('the laptop note lies over '+q);
 const lap=$('laptopalert');o.lap=lap.hidden?'-':lap.classList.contains('later')?'WAITS':lap.classList.contains('short')?'short: '+getComputedStyle(lap,'::before').content:'whole';
 for(const w of top)if(w.r[2]>innerWidth+.5||w.r[3]>o.strip[1]+.5)bad.push('header text into the strip or off the screen '+w.t);
 const nm=document.querySelector('#liveCard .lc-name');o.name=nm?.textContent||'';
 if(!nm||!nm.textContent.trim())bad.push('no book name');else for(const w of words(nm))for(const [x,y] of [[w.r[0]+2,w.r[1]+3],[(w.r[0]+w.r[2])/2,(w.r[1]+w.r[3])/2],[w.r[2]-2,w.r[3]-3]]){const t=document.elementFromPoint(x,y);if(!t||!nm.contains(t)&&!t.contains(nm))bad.push('book name covered by '+(t?.id||t?.className||'nothing'));}
o.bad=[...new Set(bad)];return o;})()`;
const FLASH={
 bought:`tradeFlash({t:'10:14:31',k:'ENTRY',x:'BUY 25500 PE ×13 via spot_orb45 at 118.85'},'entry')`,
 bought2:`tradeFlash({t:'10:14:31',k:'ENTRY',x:'BUY 25500 PE ×13 via apex_edge at 118.85'},'entry')`,
 win:`tradeFlash({t:'10:41:09',k:'EXIT',x:'SELL 25500 PE via apex_edge. = +12.30 pts · account after charges ₹+1,13,338.25'},'win')`,
 loss:`tradeFlash({t:'10:41:09',k:'EXIT',x:'SELL 25500 PE via spot_orb45. = -12.30 pts · account after charges ₹-13,338.25'},'loss')`,
 unknown:`tradeFlash({t:'10:41:09',k:'EXIT',x:'SELL 25500 PE via spot_orb45. = -12.30 pts'},'unknown')`,
 premium:`tradeFlash({t:'10:31:00',k:'PREMIUM',x:'25350 CE costs 137.8 at index 25333; it cost 133.1 here at 10:25 and the index has sat here since. +5.1 more than decay allows'},'premium')`,
 learn:`tradeFlash({t:'15:50:00',k:'LEARN',x:'2026-12-24: champion next session conductor, gates none, status COLLECTING'},'learn')`};
const WARN=['ENGINE STALE 12 s and BROKER LOGIN REFUSED — token expired, save a fresh one in the launcher','DISCONNECTED — prices frozen, reconnecting'];
// the page writes the warning anew every 250 ms: a made-up one is pinned while it is measured
const pin=w=>`(()=>{const b=document.getElementById('stale');delete b.hidden;delete b.textContent;b.textContent=${JSON.stringify(w||'')};b.hidden=${!w};${w?`Object.defineProperty(b,'hidden',{configurable:true,get:()=>false,set(){}});Object.defineProperty(b,'textContent',{configurable:true,get:()=>${JSON.stringify(w)},set(){}});`:''}})()`;
let fails=0;
try{
  let port;for(let i=0;i<300&&!port;i++){await sleep(100);try{port=fs.readFileSync(path.join(profile,'DevToolsActivePort'),'utf8').split('\n')[0].trim();}catch{}}
  const page=(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page');
  ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=waiting.get(d.id);waiting.delete(d.id);d.error?b(Error(d.error.message)):a(d.result);}else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text);};
  await send('Runtime.enable');await send('Page.enable');
  const size=async z=>{const [W,H]=z.split('x').map(Number);await send('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:false});await sleep(700);};
  await size(sizes.split(',')[0]);
  await send('Page.navigate',{url:/^http/.test(sc)?sc:'http://127.0.0.1:8846/?scenario='+sc});
  for(let i=0;i<1500;i++){await sleep(200);try{if(await js('document.readyState==="complete"&&!!window.__rig&&window.__rig.ready!==false'))break;}catch{}}
  await sleep(Number(wait0||10)*1000);
  console.log('fonts', await js(`JSON.stringify(['16px "Chakra Petch"','16px Barlow'].map(f=>document.fonts.check(f)&&[...document.fonts].some(x=>x.status==='loaded')))`));
  // the warning is written by checkStale every 250 ms: keep it out of the way while a made-up warning is measured
  if(sc==='sale'){                                      // the recorded sale: the flash comes from the page's own code, measured on every frame
    await js(`(()=>{tapePrimed=false;const old=tapeSound;window.tapeSound=s=>{s.events=[...(s.pos?[{t:s.pos.time_in,k:'ENTRY',x:'BUY '+s.pos.strike+' '+s.pos.rr+' via '+s.pos.src}]:[]),...(s.trades||[]).flatMap(t=>[{t:t.time_out,k:'EXIT',x:'SELL '+t.strike+' '+t.rr+' via '+t.src+'. = '+(t.pnl_pts<0?'-':'+')+Math.abs(t.pnl_pts)+' pts · account after charges ₹'+(t.net_rs<0?'-':'+')+Math.abs(t.net_rs??t.pnl_rs).toLocaleString('en-IN')},{t:t.time_in,k:'ENTRY',x:'BUY '+t.strike+' '+t.rr+' via '+t.src}])];old(s);};
      window.__w={n:0,flash:0,bad:{},names:{},tops:{},texts:{}};const go=()=>{const o=${LOOK};const w=window.__w;w.n++;if(o.tradeflash){w.flash++;w.texts[o.tradeflash.text]=(w.texts[o.tradeflash.text]||0)+1;}for(const b of o.bad)w.bad[b]=(w.bad[b]||0)+1;const c=document.querySelector('#liveCard .lc-own')?.textContent;w.names[c+' / '+o.name]=(w.names[c+' / '+o.name]||0)+1;w.tops[o.card[1]]=(w.tops[o.card[1]]||0)+1;requestAnimationFrame(go);};go();})()`);
    for(let i=0;i<900;i++){await sleep(200);if(await js("Object.keys(window.__w.texts).some(t=>t.startsWith('SOLD'))"))break;}
    await sleep(2500);const p=await send('Page.captureScreenshot',{format:'png'});if(pre)fs.writeFileSync(`${here}/${pre}_${sizes.split(',')[0]}.png`,Buffer.from(p.data,'base64'));await sleep(12500);
    const w=await js('window.__w');console.log(sizes.split(',')[0],'SALE',JSON.stringify(w,null,1));if(Object.keys(w.bad).length||!w.flash||Object.keys(w.tops).length>1)fails++;
  }else for(const z of sizes.split(',')){await size(z);const base=await js(LOOK);console.log('\n'+z,'quiet: header',base.bar.join(' '),'strip',base.strip.join(' '),'card',base.card.join(' '),'|',base.name.slice(0,140),base.bad.join('; ')||'ok');if(base.bad.length)fails++;
    for(const w of [null,...WARN])for(const f of [null,...Object.keys(FLASH)]){if(!w&&!f)continue;
      const o=await js(`(()=>{${pin(w)};${f?FLASH[f]:`document.getElementById('tradeflash').hidden=true`};return Promise.resolve().then(()=>0).then(()=>${LOOK});})()`);
      const moved=['bar','strip','card'].filter(k=>k!=='card'?o[k].join()!==base[k].join():o.card[1]!==base.card[1]);
      const bad=[...o.bad,...moved.map(k=>k+' moved '+base[k]+' to '+o[k])];if(bad.length)fails++;
      console.log((w?'warning'+WARN.indexOf(w):'no warning').padEnd(11),(f||'-').padEnd(8),bad.length?'BAD '+bad.slice(0,5).join('; '):'ok',(o.stale?.r||[]).join(' '),'·',(o.tradeflash?.r||[]).join(' '),'·',(o.tradeflash?.text||'').slice(0,190));}
    if(pre){await js(`(()=>{${pin(WARN[1])};${FLASH.win}})()`);await sleep(100);const p=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(`${here}/${pre}_${z}.png`,Buffer.from(p.data,'base64'));}
    await js(`(()=>{${pin(null)};document.getElementById('tradeflash').hidden=true})()`);}
  // the laptop's own note, alone and beside the others, written by the page's own function
  const LAP={battery:'LAPTOP ON BATTERY · 43% left. Plug the charger in now.',clock:'LAPTOP CLOCK IS SLOW. In Windows Date & time settings, press Sync now.',both:'LAPTOP ON BATTERY · 100% left. Plug the charger in now. LAPTOP CLOCK IS SLOW. In Windows Date & time settings, press Sync now.'};
  if(sc!=='sale')for(const z of sizes.split(',')){await size(z);const base=await js(LOOK);
    for(const [k,t] of Object.entries(LAP))for(const w of [null,...WARN])for(const f of [null,'bought','win','premium']){
      const o=await js(`(()=>{laptopAlert=()=>${JSON.stringify(t)};renderHealth({});${pin(w)};${f?FLASH[f]:`document.getElementById('tradeflash').hidden=true`};return Promise.resolve().then(()=>0).then(()=>0).then(()=>${LOOK});})()`);
      const moved=['bar','strip','card'].filter(q=>q!=='card'?o[q].join()!==base[q].join():o.card[1]!==base.card[1]),bad=[...o.bad,...moved.map(q=>q+' moved')];if(bad.length)fails++;
      console.log(z,k.padEnd(8),(w?'warning'+WARN.indexOf(w):'no warning').padEnd(11),(f||'-').padEnd(8),bad.length?'BAD '+bad.slice(0,5).join('; '):'ok',o.lap,'·',(o.laptopalert?.r||[]).join(' '),'·',(o.tradeflash?.text||'').slice(0,90));}
    if(pre){await js(`(()=>{${pin(WARN[1])};${FLASH.win};laptopAlert=()=>${JSON.stringify(LAP.both)};renderHealth({})})()`);await sleep(200);const p=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(`${here}/${pre}_lap_${z}.png`,Buffer.from(p.data,'base64'));}
    await js(`(()=>{laptopAlert=()=>'';renderHealth({});${pin(null)};document.getElementById('tradeflash').hidden=true})()`);}
  console.log('\nFAILS',fails,'page errors',errors.length,errors.slice(0,3).join(' | ').slice(0,400));
}catch(e){console.log('FAILED',e.stack);}
finally{try{await send('Browser.close');}catch{}setTimeout(()=>{chrome.kill();try{fs.rmSync(profile,{recursive:true,force:true});}catch{}process.exit(0);},800);}
