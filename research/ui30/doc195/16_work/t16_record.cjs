'use strict';
// The counted record: always there, last, short, quiet, and nothing else changes. node t16_record.cjs <old insight-levels.js> <new insight-levels.js>
const fs=require('node:fs'),assert=require('node:assert/strict');
const [oldF,newF]=process.argv.slice(2);
const load=f=>{const w={};new Function('window',fs.readFileSync(f,'utf8'))(w);w.niftyBreadth=[];return w.ApexLevels;};
const A=load(oldF),B=load(newF),day='2026-12-22',expiry='2026-12-29',T=1e6,BASE=36000;
const hms=t=>[Math.floor(t/3600),Math.floor(t%3600/60),t%60].map(n=>String(n).padStart(2,'0')).join(':');
const state=(i,px,o={})=>({now:day+' '+hms(BASE+i),mode:'live',feed:'LIVE',published_s:T+i,reconnects:0,w0:expiry,blackout:{on:false,gaps_today:0},health:{lag_s:.1},atm:25000,
  fut_ltp:px,fut:px,fut_age:.1,fut_trade_age_s:.1,domino:{sigma15:6},...o});
const RECORD='Levels held 50 in 100, like any price · pays from 55';
let n=0,most=0,scored=0,seed=7; const rnd=()=>(seed=(seed*1103515245+12345)%2147483648)/2147483648;
function both(i,px,side,o){
  const a=A(state(i,px,o),side,{}).structure,b=B(state(i,px,o),side,{}).structure, old=a.facts.badges,now=b.facts.badges;
  assert.deepEqual(now.at(-1),{text:RECORD,tone:'quiet'}); assert.deepEqual(now.slice(0,-1),old.slice(0,9)); assert.ok(old.length<=9,'a tenth badge would be lost: '+old.length); assert.ok(now.length<=10&&RECORD.length<=72&&RECORD.split(' ').filter(w=>w!=='·').length<=12);
  const strip=r=>JSON.stringify({...r,facts:{...r.facts,badges:0}}); assert.equal(strip(b),strip(a)); most=Math.max(most,old.length); n++; if(a.quality)scored++; return b;
}
for(const side of ['CE','PE']){
  A.reset();B.reset(); let px=25040; const o={fut_hi:25060,fut_lo:24950,fut_prev:24980};
  for(let i=0;i<6000;i++){                                            // a hundred minutes: jumps, silences and resets included
    px+=(rnd()-.5)*6+(rnd()<.003?(rnd()-.5)*60:0)-(px-25020)*.004; const gap=i%1500>1460, lost=i%2100===2099;
    both(i,Math.round(px*20)/20,side,{...o,...(gap?{fut_age:9,fut_trade_age_s:9}:{}),...(lost?{reconnects:1}:{})});
  }
}
console.log('ok',n,'readings,',scored,'with a score: only the last badge is new; most badges before it',most);
