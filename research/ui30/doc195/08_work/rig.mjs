// Loads the page's own files (copies taken 25 Dec 11:16) and drives them one second at a time. No engine, no network.
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url));
export function load(repair=true,levels='insight-levels.now.js',model='insight-model.now.js'){
  const w={niftyBreadth:[]};
  new Function('window',fs.readFileSync(path.join(here,model),'utf8'))(w);          // sets window.ApexSwitches (frozen) and ApexEvidence
  w.ApexSwitches={...w.ApexSwitches,LEVEL_HISTORY_REPAIR:repair};
  new Function('window',fs.readFileSync(path.join(here,levels),'utf8'))(w);
  return w;
}
export const DAY='2026-12-24', OPEN=Date.parse(DAY+'T09:15:00+05:30')/1000, W0='2026-12-29';
export const ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
// One publication. fut: futures price or null. marks: {'25400|CE':price} or null.
export function pub(w,t,fut,marks,extra={}){
  const s={mode:'live',feed:'LIVE',now:ist(t),published_s:t+.2,w0:W0,reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.2},
    atm:25400,eq:[],fo_close:'15:30',...extra};
  if(fut!=null)Object.assign(s,{fut_ltp:fut,fut:fut,fut_age:.2,fut_trade_stamp_s:t,fut_trade_age_s:.2});
  if(marks){
    const m=Object.fromEntries(Object.entries(marks).map(([k,p])=>[k,[p,t]]));
    w.niftyBreadth=[{day:DAY,made:t+.1,stocks:Array(50).fill({}),anchors:{day:DAY,made:t+.1,generation:0,expiry:W0,previous:'2026-12-23',second:'2026-12-22',marks:m,options:{},future:{}}}];
  }
  return s;
}
// The row exactly as the score takes it: the model's own assess() on the page's own structure().
export function row(w,s,side='CE'){
  const x=w.ApexLevels(s,side,{}).structure;
  const r=w.ApexEvidence.assess({structure:x},false,true).rows[4];
  return {x,r,points:r.points,covered:r.budget*r.quality,value:r.value,rec:x.facts?.record||{},ruler:x.facts?.ruler,re:x.reactions||{}};
}
