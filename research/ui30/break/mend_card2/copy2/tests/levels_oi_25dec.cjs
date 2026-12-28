'use strict';
// docs/194 section 4, ideas 4 to 6. Constructed publications only. node tests/levels_oi_25dec.cjs   (SRC = another static folder)
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const dir=process.env.SRC||path.join(__dirname,'../apex/static');
const load=(...names)=>{const w={niftyBreadth:[],ApexSwitches:{LEVEL_HISTORY_REPAIR:true,REPEATED_OI_POLL_REPAIR:true}};for(const n of names)new Function('window',fs.readFileSync(path.join(dir,n),'utf8'))(w);return w;};
const day='2026-12-24',expiry='2026-12-29',T=Date.parse(day+'T10:00:00+05:30')/1000;
const ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
let bad=0;const check=(n,f)=>{try{f();console.log('ok',n);}catch(e){bad++;console.error('FAIL',n,'·',e.message.split('\n')[0]);}};
const base=t=>({now:ist(t),published_s:t,mode:'live',feed:'LIVE',w0:expiry,reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.1},eq:[]});

// idea 5 · support is only tested when the futures history survives ordinary prints
const lw=load('insight-levels.js'),L=lw.ApexLevels;
const fut=(t,px,stamp=t,over={})=>L({...base(t),fut_ltp:px,fut_age:.1,fut_trade_stamp_s:stamp,
  fut_trade_age_s:stamp>t?null:t-stamp,atm:25000,...over},'CE',{}).structure;
const PATH=[25030,25030,25012,25001,25000,25001,25012,25020];        // comes to 25000, holds, leaves
check('S/R · one print stamped a second earlier does not erase a held level',()=>{
  L.reset();PATH.forEach((p,i)=>fut(T+i,p));
  assert.equal(fut(T+8,25020).reactions.FUT.support?.count,1);
  assert.equal(fut(T+9,25020,T+7).reactions.FUT.support?.count,1);
});
check('S/R · a stamp one second ahead of the laptop is not a gap',()=>{
  L.reset();PATH.forEach((p,i)=>fut(T+i+.5,p,i===4?T+i+1:T+i));
  assert.equal(fut(T+8.5,25020,T+8).reactions.FUT?.support?.count,1);
});
check('S/R · eight seconds without a trade, quotes still arriving, is not a gap',()=>{
  L.reset();let i=0;for(const p of PATH.slice(0,5))fut(T+i++,p);
  const last=T+i-1;for(;i<12;i++)fut(T+i,25000,last);
  for(const p of [25001,25012,25020])fut(T+i++,p);
  const r=fut(T+i,25020);assert.equal(r.reactions.FUT.support?.count,1);assert.equal(r.facts.record.gaps,0);
});
check('S/R control · a silent quote, a counted gap and a real rewind still restart the watch',()=>{
  L.reset();PATH.slice(0,5).forEach((p,i)=>fut(T+i,p));
  for(let i=5;i<12;i++)fut(T+i,25000,T+4,{fut_age:i-4+5});
  fut(T+12,25001);fut(T+13,25012);let r=fut(T+14,25020);
  assert.equal(r.reactions.FUT.support,null);assert.equal(r.facts.record.gaps,1);
  L.reset();PATH.forEach((p,i)=>fut(T+i,p));assert.equal(fut(T+3,25020).reactions.FUT.support,null);
});

check('S/R · the map of the nearest levels is the same for a call and a put; only the sentence is the side’s own, and the card words it alike',()=>{
  const src=fs.readFileSync(path.join(dir,'insights.js'),'utf8'),i=src.indexOf('const room=(r,rr)=>{'),room=new Function(src.slice(i,src.indexOf('};',i)+2)+'return room;')();
  const both=(t,px)=>['CE','PE'].map(rr=>L({...base(t),fut_ltp:px,fut_age:.1,fut_trade_stamp_s:t,fut_trade_age_s:0,atm:25000},rr,{}).structure.facts?.ruler);
  L.reset();const seen=new Set();let n=0;
  [...PATH,25030,25048,25050,25049,25036,25020,25004,25000,24999,24988,24960,24975].forEach((p,k)=>{const [c,q]=both(T+k,p);if(!c)return assert.equal(q,c);n++;
    const {line:a,...x}=c,{line:b,...y}=q;assert.deepEqual(x,y);assert.equal(room(c,'CE'),a);assert.equal(room(q,'PE'),b);assert.equal(room(q,'CE'),a);seen.add(a.replace(/\d+/g,'#'));seen.add(b.replace(/\d+/g,'#'));});
  assert.ok(n>10,'maps seen '+n);assert.ok(seen.size>=3,[...seen].join(' | '));
});
// idea 4 · open interest
check('S/R · LEVEL_HISTORY_REPAIR false: an ordinary late print erases the level, as before',()=>{
  lw.ApexSwitches={LEVEL_HISTORY_REPAIR:false};
  try{L.reset();PATH.forEach((p,i)=>fut(T+i,p));fut(T+8,25020);assert.equal(fut(T+9,25020,T+7).reactions.FUT.support,null);}
  finally{lw.ApexSwitches={LEVEL_HISTORY_REPAIR:true};}
});
const fw=load('insight-flows.js'),F=fw.ApexFlows;
const strikes=Array.from({length:21},(_,i)=>24500+50*i);
const oi=(t,stamp,shift,spot=25000)=>F({...base(t),atm:Math.round(spot/50)*50,spot,heroes:[],chain_expiry:expiry,chain_stamp_s:stamp,
  pressure:{chain_age:t-stamp,pair_skew_s:2},chain:strikes.map(k=>[k,100000+(shift?.[0]||0),100000+(shift?.[1]||0)])},'CE',{}).position;
const poll=(n,shift,spot)=>{let r;for(let i=0;i<100;i+=4)r=oi(T+100*n+i+1,T+100*n,shift,spot);return r;};
check('OI · a repeated broker chain is no reading, not a covered zero',()=>{
  F.reset();poll(0);assert.ok(poll(1,[500,900]).quality>0);
  for(let n=2;n<6;n++)poll(n,[500,900]);
  const r=poll(6,[500,900]);assert.equal(r.quality,0);assert.equal(r.value,null);
});
check('OI · twenty minutes of change is not scored as one 100 s step',()=>{
  F.reset();poll(0);for(let n=1;n<12;n++)poll(n);
  const r=poll(12,[4000,-1000]);assert.equal(r.quality,0,'value '+r.value);
  assert.ok(poll(13,[4100,-900]).quality>0);
});
check('OI control · a moving centre alone and equal offsetting changes give no direction',()=>{
  F.reset();poll(0,[0,0],25000);
  let r=oi(T+101,T+100,null,25200);assert.ok(!r.value);
  F.reset();const two=(t,st,d)=>F({...base(t),atm:25000,spot:25000,heroes:[],chain_expiry:expiry,chain_stamp_s:st,pressure:{chain_age:t-st,pair_skew_s:2},
    chain:strikes.map((k,i)=>[k,100000+(i===10?d:i===11?-d:0),100000])},'CE',{}).position;
  two(T+1,T,0);r=two(T+101,T+100,5000);assert.equal(r.value,0);assert.ok(r.quality>0);
});

check('OI · REPEATED_OI_POLL_REPAIR false: counted as before, but the row states the true age, never "fresh"',()=>{
  fw.ApexSwitches={REPEATED_OI_POLL_REPAIR:false};
  try{
    F.reset();poll(0);poll(1,[500,900]);for(let n=2;n<6;n++)poll(n,[500,900]);
    const r=poll(6,[500,900]);assert.ok(r.quality>0);assert.equal(r.value,0);
    assert.ok(r.facts.badges.some(b=>/^Broker repeated the same figures · they are \d+ (s|min) old$/.test(b.text)),JSON.stringify(r.facts.badges));assert.match(r.face,/^Same figures for \d+ min$/);
    assert.ok(r.facts.oi.sameS>=500&&r.facts.oi.ageS>=500);assert.doesNotMatch(JSON.stringify([r.face,r.facts.badges,r.facts.oi]),/fresh/i);
  }finally{fw.ApexSwitches={REPEATED_OI_POLL_REPAIR:true};}
});

// idea 6 · the words beside a zero (the page's own lines, run as they stand)
check('Sellers · a zero from two disagreeing methods is not called quiet',()=>{
  const src=fs.readFileSync(path.join(dir,'insights.js'),'utf8'),a=src.indexOf('const state6='),b=src.lastIndexOf('\n',src.lastIndexOf('const rec6',a)>0?src.lastIndexOf('const rec6',a):a);
  const say=(m,f)=>new Function('r',src.slice(b,src.indexOf(';',a)+1)+'return state6;')({id:'sellers',quality:1,value:0,facts:{record:{sell_value_moving:m,sell_value_fixed:f,sell_templates_stressed:5}}});
  assert.match(say(12,-9),/unclear/);assert.doesNotMatch(say(0,0),/no seller stress/);
});
process.exitCode=bad?1:0;
