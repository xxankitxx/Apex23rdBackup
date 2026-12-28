'use strict';
// docs/183 C-01, whole pipeline. The REAL level, stock and flow calculators
// loaded into one window behind the REAL shared calculator, fed the same
// publication sequence three ways: through the calculator the page uses,
// through a second instance marked as the session observer, and straight
// into the level module. docs/183 showed that the module-level tests could
// pass while the shared controller wiped the history; this file fails if
// that happens again. Constructed publications only.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const src=f=>fs.readFileSync(path.join(__dirname,'../apex/static',f),'utf8');
function build(observer=false){
  const w={evidenceObserver:observer,niftyBreadth:[]};
  for(const f of ['insight-levels.js','insight-stocks.js','insight-flows.js','insight-model.js'])new Function('window',src(f))(w);
  return w;
}
const day='2026-12-22',expiry='2026-12-29',T=1e6,BASE=36000;
const hms=t=>[Math.floor(t/3600),Math.floor(t%3600/60),Math.floor(t%60)].map(n=>String(n).padStart(2,'0')).join(':');
const state=(i,px,o={})=>({now:day+' '+hms(BASE+i),mode:'live',champion:'conductor',feed:'LIVE',published_s:T+i,reconnects:0,w0:expiry,
  blackout:{on:false,gaps_today:0},health:{lag_s:.1},atm:25000,fut_ltp:px,fut:px,fut_age:.1,fut_trade_age_s:.1,
  domino:{sigma15:6},conductor:{policy:'summit',features:[]},trades:[],heroes:[],lot_size:65,book:{capital:100000},...o});
const HOLD=[25010,25010,25002,25008];            // support at the 25,000 round number, tested and held
let cases=0;
function test(name,fn){try{fn();cases++;console.log('ok',name);}catch(e){console.error('FAIL',name);throw e;}}
const structure=f=>f.current.rows[4];            // support and resistance row of the combined reading
const supportTests=r=>r.reactions?.FUT?.support;

// The same walk through one route. `through` is 'model' or 'module'.
function walk(w,calc,steps){
  let out;
  for(const [i,px,o] of steps){
    const s=state(i,px,o);
    out=calc ? structure(calc.next(s,'CE',null)) : w.ApexLevels(s,'CE',{}).structure;
  }
  return out;
}
const tested=[...HOLD.map((p,i)=>[i,p])];

test('the three routes agree on an uninterrupted stream',()=>{
  for(const observer of [false,true]){
    const w=build(observer),m=w.ApexEvidence.create();
    const viaModel=walk(w,m,tested);
    const direct=walk(build(),null,tested);
    assert.ok(viaModel.quality>0,'the model shows the demonstrated level');
    assert.equal(viaModel.value,direct.value);assert.equal(viaModel.quality,direct.quality);
    assert.ok(supportTests(viaModel));
  }
});

for(const [label,extra,jump] of [
  ['an ordinary reconnect',{reconnects:1},0],
  ['a counted feed gap',{blackout:{on:false,gaps_today:1}},0],
  ['4.6 seconds of silence',{},4.6],
]){
  test('a completed level survives '+label+' through the shared calculator and the observer',()=>{
    for(const observer of [false,true]){
      const w=build(observer),m=w.ApexEvidence.create();
      const before=walk(w,m,tested);
      assert.ok(before.quality>0);
      const after=walk(w,m,[[4+jump,25009,extra]]);
      assert.equal(m.recovery().hard,1,'no wipe');assert.equal(m.recovery().soft,1);
      assert.ok(after.quality>0,label+': the tested level is still scored, observer='+observer);
      assert.ok(supportTests(after),'its reaction record is still there');
    }
  });
}

test('a blackout pauses the reading and the completed level returns after it; nothing is scored while dark',()=>{
  const w=build(),m=w.ApexEvidence.create();
  walk(w,m,tested);
  const dark=m.next(state(4,25009,{blackout:{on:true,gaps_today:1}}),'CE',null);
  assert.equal(dark.current.coverage,0);assert.match(dark.current.text,/Market data unavailable/);
  m.next(state(5,25009,{blackout:{on:true,gaps_today:1}}),'CE',null);
  const back=walk(w,m,[[6,25009,{blackout:{on:false,gaps_today:1}}]]);
  assert.ok(back.quality>0);assert.equal(m.recovery().hard,1);
});

test('a visit that was open when the stream broke cannot settle through the break',()=>{
  // price leaves the level and returns to it (the visit opens at i=2), then the stream breaks
  const open=[[0,25010],[1,25010],[2,25002]];
  const a=build(),ma=a.ApexEvidence.create();
  walk(a,ma,open);
  const cut=walk(a,ma,[[3,25008,{reconnects:1}]]);          // the "bounce" arrives on the far side of a reconnect
  assert.equal(cut.quality,0,'no hold is credited across the break');
  // the identical prices without a break do settle: the difference is the break alone
  const b=build(),mb=b.ApexEvidence.create();
  walk(b,mb,open);
  assert.ok(walk(b,mb,[[3,25008]]).quality>0);
});

test('a reversed clock, a new expiry and a new day leave no earlier level behind',()=>{
  for(const [label,next] of [
    ['clock',s=>({...s,published_s:T+1,now:day+' '+hms(BASE+1)})],
    ['expiry',s=>({...s,w0:'2027-01-05'})],
    ['day',s=>({...s,now:'2026-12-23 09:15:05',published_s:T+86400})],
  ]){
    const w=build(),m=w.ApexEvidence.create();
    assert.ok(walk(w,m,tested).quality>0);
    const after=structure(m.next(next(state(4,25040)),'CE',null));
    assert.equal(m.recovery().hard,2,label);
    assert.equal(after.quality,0,label+': nothing from before may score');
    assert.ok(!supportTests(after),label);
  }
});

test('after a full loss of history the reading cannot be numeric at once, and says what it waits for',()=>{
  // docs/183: with stocks and sellers needing a prior minute, a freshly wiped
  // calculator can cover at most 15+30+12+15 = 72 of the 75 points needed.
  const A=build().ApexEvidence;
  const full={quality:1,value:100,detail:'x',pending:false},none={reason:'needs a prior minute'};
  const a=A.assess({anchor:full,stocks:none,flow:full,position:full,structure:full,sellers:none},true,false);
  assert.equal(a.coverage,72);assert.equal(a.score,null);assert.equal(a.grade,'Insufficient evidence');
});

console.log('PASS '+cases+' whole-pipeline cases (ideas184_pipeline): tab, observer and module routes through one interruption each');
