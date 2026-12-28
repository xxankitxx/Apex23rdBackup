// K4: does the page's clock keep up with the server when many folds are open?  node lag.mjs [--size 1366x768] [--inner 1]
// Compares the clock the page shows with the time of the newest publication the server sends (my own socket beside the page's).
import fs from 'node:fs';import {open} from './cdp.mjs';
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];};
const [W,H]=arg('size','1366x768').split('x').map(Number);
const p=await open([W,H]);const t0=Date.now(),el=()=>((Date.now()-t0)/1000).toFixed(0)+'s';
await p.go('http://127.0.0.1:8874/?scenario=held_win&warm=60');await p.sleep(5000);
let srv='',n=0,spot=null,last=null;const ws=new WebSocket('ws://127.0.0.1:8874/ws/state');
ws.onmessage=m=>{try{const d=JSON.parse(m.data);if(d.now){srv=String(d.now).slice(11,19);n++;}if(typeof d.spot==='number')spot=d.spot;if(d.pos&&typeof d.pos.last==='number')last=d.pos.last;}catch{}};
await new Promise(r=>{ws.onopen=r;setTimeout(r,3000);});
const secs=s=>{const m=/(\d\d):(\d\d):(\d\d)/.exec(s||'');return m?m[1]*3600+m[2]*60+ +m[3]:NaN;};
const probe=`(async()=>{const t=s=>{const e=document.querySelector(s);return e?e.innerText.replace(/\\s+/g,' ').trim():null;};const a=performance.now();await new Promise(r=>setTimeout(r,0));const loop=Math.round(performance.now()-a);
  return {clock:t('#clock'),spot:t('#spot'),now:(t('#liveCard .lc-now')||'').replace('NOW ',''),held:(t('#liveCard .lc-time')||'').slice(0,16),health:t('#health')||t('#feed'),fresh:t('#liveCard .lc-fresh')||t('#liveCard .lc-tag'),stale:t('#stale'),total:t('#liveCard .lc-total')||t('#insCall'),loop,docH:document.documentElement.scrollHeight,open:document.querySelectorAll('details[open]').length};})()`;
const look=async tag=>{const a=Date.now();const f=await p.js(probe);const took=Date.now()-a;const lag=secs(srv)-secs(f.clock);
  console.log(`[${el()}] ${tag} page clock ${f.clock} · server ${srv} · clock behind ${lag} s · page Nifty ${f.spot} / server ${spot} · page NOW ${f.now} / server ${last} · ${f.held} · health "${f.health}" · card "${f.fresh}" · total "${f.total}" · strip "${f.stale||''}" · open folds ${f.open} · page ${f.docH} px · loop ${f.loop} ms · probe ${took} ms`);return lag;};
const phase=async(tag,seconds,step)=>{const worst=[];for(let i=0;i<seconds/step;i++){await p.sleep(step*1000);worst.push(await look(tag));}return Math.max(...worst.filter(Number.isFinite));};
const out={};
const SETS={
  all:[['folds closed',``,20,5],['13 folds open',`for(const d of document.querySelectorAll('details.fold'))d.open=true;`,40,5],['every inner fold open',`for(const d of document.querySelectorAll('details.fold details'))d.open=true;`,70,10],['all closed again',`for(const d of document.querySelectorAll('details'))d.open=false;`,30,5]],
  fix:[['folds closed',``,10,5],
    ['Market evidence, every table open',`document.getElementById('fold-evidence').open=true;for(const d of document.querySelectorAll('#fold-evidence details'))d.open=true;`,50,10],
    ['every fold and inner fold open',`for(const d of document.querySelectorAll('details'))d.open=true;`,60,10],
    ['all closed again',`for(const d of document.querySelectorAll('details'))d.open=false;`,15,5]],
  real:[['folds closed',``,10,5],
    ['About this trade + its two More',`const f=document.getElementById('fold-trade');f.open=true;for(const d of f.querySelectorAll('details'))d.open=true;`,40,8],
    ['closed again',`for(const d of document.querySelectorAll('details'))d.open=false;`,15,5],
    ['Market evidence + Details',`document.getElementById('fold-evidence').open=true;document.getElementById('insDetails').open=true;`,40,8],
    ['+ the six rows opened',`for(const d of document.querySelectorAll('#insFactors > details'))d.open=true;`,40,8],
    ['+ every table in them',`for(const d of document.querySelectorAll('#fold-evidence details'))d.open=true;`,50,10],
    ['all closed again',`for(const d of document.querySelectorAll('details'))d.open=false;`,20,5]]};
for(const [tag,js,seconds,step] of SETS[arg('set','all')]){if(js)await p.js(`(()=>{${js}})()`);out[tag]=await phase(tag,seconds,step);}
console.log('worst clock lag by phase (s):',JSON.stringify(out));
ws.close();p.close();process.exit(0);
