// K4: two short looks in one Chrome run.  node probe.mjs [--size 1366x768]
// 1) where the time goes when the Market evidence fold stands open with every table in it (the page then falls behind its stream)
// 2) the three lines of the strip that the recorded day never shows (laptop alert, bought/sold flash, premium flash): drawn by the page's own functions
import fs from 'node:fs';import {open} from './cdp.mjs';
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];};
const [W,H]=arg('size','1366x768').split('x').map(Number);
const p=await open([W,H]);const t0=Date.now(),el=()=>((Date.now()-t0)/1000).toFixed(0)+'s',say=(...a)=>console.log(`[${el()}]`,...a);
await p.go('http://127.0.0.1:8874/?scenario=held_win&warm=60');await p.sleep(4000);
const prof=async(tag,secs)=>{await p.send('Profiler.enable');await p.send('Profiler.setSamplingInterval',{interval:1000});await p.send('Profiler.start');await p.sleep(secs*1000);const {profile}=await p.send('Profiler.stop');
  const by=new Map(profile.nodes.map(n=>[n.id,n])),par=new Map();for(const n of profile.nodes)for(const c of n.children||[])par.set(c,n.id);
  const self=new Map(),incl=new Map();let total=0;
  profile.samples.forEach((id,i)=>{const dt=(profile.timeDeltas[i]||0)/1000;total+=dt;const key=n=>{const f=n.callFrame;return `${f.functionName||'(anonymous)'} ${f.url.split('/').pop()}:${f.lineNumber+1}`;};
    self.set(key(by.get(id)),(self.get(key(by.get(id)))||0)+dt);const seen=new Set();for(let x=id;x;x=par.get(x)){const k=key(by.get(x));if(seen.has(k))continue;seen.add(k);incl.set(k,(incl.get(k)||0)+dt);}});
  const top=(m,n,f=()=>true)=>[...m].filter(([k])=>f(k)).sort((a,b)=>b[1]-a[1]).slice(0,n).map(([k,v])=>`${Math.round(v)} ms ${k}`);
  say(tag,`profile of ${Math.round(total)} ms`);console.log('  own time:',top(self,9).join(' | '));console.log('  with what they call:',top(incl,16,k=>/\.js:/.test(k)).join(' | '));};
await prof('folds closed',5);
await p.js(`(()=>{document.getElementById('fold-evidence').open=true;document.getElementById('insDetails').open=true;for(const d of document.querySelectorAll('#insFactors > details'))d.open=true;})()`);await p.sleep(3000);
await prof('Market evidence + Details + six rows',5);
const n=await p.js(`(()=>{let n=0;for(const d of document.querySelectorAll('#fold-evidence details')){if(!d.open){d.open=true;n++;}}return [n,document.querySelectorAll('#fold-evidence details').length,document.querySelectorAll('#fold-evidence *').length,document.querySelectorAll('#fold-evidence tr').length];})()`);
say('opened',n[0],'more inner folds of',n[1],'in Market evidence ·',n[2],'elements ·',n[3],'table rows');await p.sleep(5000);
await prof('Market evidence, every table open',8);
await p.js(`(()=>{for(const d of document.querySelectorAll('details'))d.open=false;scrollTo(0,0);})()`);await p.sleep(6000);
// 2) the strip
const geo=`(()=>{const r=s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();return [Math.round(b.top),Math.round(b.height)];};const t=s=>{const e=document.querySelector(s);return e&&!e.hidden&&e.checkVisibility({visibilityProperty:true})?{text:e.innerText.replace(/\\s+/g,' ').trim(),box:[Math.round(e.getBoundingClientRect().left),Math.round(e.getBoundingClientRect().width)],cut:e.scrollWidth>e.clientWidth+1,px:parseFloat(getComputedStyle(e).fontSize)}:null;};
  return {bar:r('header.bar'),strip:r('#strip'),stripCut:(()=>{const e=document.querySelector('#strip');return [e.scrollWidth,e.clientWidth,e.scrollHeight,e.clientHeight];})(),card:r('#liveCard'),laptop:t('#laptopalert'),flash:t('#tradeflash'),stale:t('#stale')};})()`;
say('before',JSON.stringify(await p.js(geo)));
say('functions in reach:',await p.js(`[typeof window.renderHealth,typeof window.tradeFlash,typeof window.laptopAlert].join(',')`));
await p.js(`(()=>{const o=window.renderHealth;window.__k4rh=o;window.renderHealth=h=>o(Object.assign({},h,{on_battery:38}));})()`);await p.sleep(1500);
say('laptop alert',JSON.stringify(await p.js(geo)));await p.pic(`pics/strip_laptop_${W}.png`,[0,0,W,130]);
await p.js(`tradeFlash({x:'ENTRY 25350 CE via spot_pb45.',t:'10:14:20'},'entry')`);await p.sleep(500);
say('alert + bought flash',JSON.stringify(await p.js(geo)));await p.pic(`pics/strip_laptop_flash_${W}.png`,[0,0,W,130]);
await p.js(`(()=>{window.renderHealth=window.__k4rh;})()`);await p.sleep(1500);
say('bought flash alone',JSON.stringify(await p.js(geo)));await p.pic(`pics/strip_bought_${W}.png`,[0,0,W,130]);
await p.js(`tradeFlash({x:'EXIT 25450 PE via spot_orb45. account after charges ₹+13,338',t:'10:26:48'},'win')`);await p.sleep(500);
say('sold flash',JSON.stringify(await p.js(geo)));await p.pic(`pics/strip_sold_${W}.png`,[0,0,W,130]);
await p.js(`tradeFlash({x:'25450 PE dearer by 6.2 with the index back at 25,340',t:'10:21:05'},'premium')`);await p.sleep(500);
say('premium flash',JSON.stringify(await p.js(geo)));await p.pic(`pics/strip_premium_${W}.png`,[0,0,W,130]);
await p.js(`document.getElementById('tradeflash').hidden=true`);
say('errors',JSON.stringify(p.errors.slice(0,4)));
p.close();process.exit(0);
