// K4: where does the page lose its time when the evidence tables stand open?  node lagwhy.mjs [--size 1366x768] [--open evidence|all]
// For every publication: when my own socket got it, when the page's handler got it (noteAges), when the page drew it (installState) and how long that took.
import fs from 'node:fs';import {open} from './cdp.mjs';
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];};
const [W,H]=arg('size','1366x768').split('x').map(Number);
const p=await open([W,H]);
await p.go('http://127.0.0.1:8874/?scenario=held_win&warm=60');await p.sleep(4000);
const mine=new Map();const ws=new WebSocket('ws://127.0.0.1:8874/ws/state');
ws.onmessage=m=>{try{const d=JSON.parse(m.data);if(d.now&&!mine.has(d.now))mine.set(d.now,Date.now());}catch{}};
await new Promise(r=>{ws.onopen=r;setTimeout(r,3000);});
await p.js(`(()=>{window.__lw={got:[],drew:[],tasks:[]};const na=window.noteAges,is=window.installState,rn=window.render;
  window.noteAges=d=>{if(d&&d.now)window.__lw.got.push([d.now,Date.now()]);return na(d);};
  window.installState=d=>{const a=performance.now(),t=Date.now();try{return is(d);}finally{window.__lw.drew.push([d.now,t,Math.round(performance.now()-a)]);}};
  try{new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lw.tasks.push(Math.round(e.duration));}).observe({entryTypes:['longtask']});}catch(e){}
  return typeof na+typeof is;})()`);
const run=async(tag,secs)=>{await p.js(`(()=>{window.__lw.got.length=0;window.__lw.drew.length=0;window.__lw.tasks.length=0;})()`);await p.sleep(secs*1000);
  const r=await p.js(`window.__lw`);const med=a=>{if(!a.length)return null;const s=[...a].sort((x,y)=>x-y);return s[Math.floor(s.length/2)];},max=a=>a.length?Math.max(...a):null;
  const gotLate=r.got.filter(([n])=>mine.has(n)).map(([n,t])=>t-mine.get(n)),drewLate=r.drew.filter(([n])=>mine.has(n)).map(([n,t,d])=>t+d-mine.get(n)),dur=r.drew.map(x=>x[2]);
  const long=r.tasks.reduce((a,b)=>a+b,0);
  console.log(`${tag} (${secs} s): publications reaching the page ${r.got.length} (${(r.got.length/secs).toFixed(1)}/s), drawn ${r.drew.length} · the page's handler got them ${med(gotLate)} ms after my socket (worst ${max(gotLate)}) · drawn ${med(drewLate)} ms after (worst ${max(drewLate)}) · one drawing takes ${med(dur)} ms (worst ${max(dur)}), all drawings ${dur.reduce((a,b)=>a+b,0)} ms · tasks over 50 ms: ${r.tasks.length}, together ${long} ms, longest ${max(r.tasks)} ms`);};
await run('folds closed',10);
if(arg('open','evidence')==='all')await p.js(`(()=>{for(const d of document.querySelectorAll('details'))d.open=true;})()`);
else await p.js(`(()=>{document.getElementById('fold-evidence').open=true;for(const d of document.querySelectorAll('#fold-evidence details'))d.open=true;})()`);
await run('tables open, first 15 s',15);await run('tables open, next 15 s',15);await run('tables open, next 15 s',15);
await p.js(`(()=>{for(const d of document.querySelectorAll('details'))d.open=false;})()`);await run('closed again',12);
ws.close();p.close();process.exit(0);
