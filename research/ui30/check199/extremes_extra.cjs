// Independent contract tests for the observer/UI S/R tracker. Fabricated values
// only. No browser, account, network, market history or trading engine involved.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path');
const w = {};
new Function('window', fs.readFileSync(path.resolve(__dirname, '../../../apex/static/insight-extremes.js'), 'utf8'))(w);
const X = w.ApexExtremes;
let passed=0, failed=0;
function check(title, run) {
  try { run(); passed++; console.log('ok',title); }
  catch(e) { failed++; console.error('FAIL',title,e.stack); }
}
const at = s => Date.parse('2026-12-28T'+s+'+05:30')/1000;
const open=at('09:15:00'), stop=at('15:00:00'), T=at('11:00:00');
const stamp=t=>new Date((Math.floor(t)+19800)*1000).toISOString().slice(0,19).replace('T',' ');
function pub(t, extra={}) {
  return {mode:'live',feed:'LIVE',phase:'OPEN',w0:'2026-12-29',published_s:t,now:stamp(t),
    blackout:{on:false}, health:{lag_s:0.15},spot:25123,spot_range:{age:0},fut:25219,
    fut_ltp:25222,fut_age:0,fut_trade_age_s:0,fut_trade_stamp_s:t,...extra};
}
function sample(t,value,side='CE',quality=0.5) {
  return {at:t,side,score:null,grade:'Insufficient evidence',rows:[null,null,null,null,
    {id:'structure',budget:15,quality,value,points:15*quality*value/100},null]};
}
function take(tr,t,v,extra={},side='CE',q=0.5) { return tr.observe(pub(t,extra),sample(t,v,side,q)); }
const copy=o=>JSON.parse(JSON.stringify(o));
function pair() {
  const tr=X.create();
  take(tr,T,25);
  return take(tr,T+10,-35,{spot:25002,fut_ltp:25100});
}
check('strict publication boundaries and millisecond fidelity, frozen at 15:00',()=>{
  const tr=X.create();
  for(const t of [open-1,open]) assert.equal(take(tr,t,99),null);
  take(tr,open+0.001,23.002);
  take(tr,stop-0.001,-3.5,{spot:25200,fut_ltp:25288});
  const x=tr.snapshot();
  assert.equal(x.n,2);
  assert.deepEqual([x.high.clock,x.low.clock],['09:15:00.001','14:59:59.999']);
  assert.equal(x.high.at,open+0.001);
  assert.deepEqual([x.low.at,x.low.spot,x.low.fut],[stop-0.001,25200,25288]);
  for(const t of [stop,stop+0.001,stop+1800]) assert.deepEqual(take(tr,t,-90),x);
  assert.deepEqual(take(tr,T,95),x,'late earlier observation must not rewrite the closed session');
});
check('high/low use unrounded S/R, independent of scaling, position direction and total grade',()=>{
  const tr=X.create();
  take(tr,T,20.001);
  take(tr,T+0.25,-20.002,{spot:25124,fut_ltp:25223},'PE',.01);
  take(tr,T+0.5,31,{spot:25106,fut_ltp:25204},'PE',.05);
  const x=tr.snapshot(), put=X.view(x,'PE');
  assert.deepEqual([x.high.value,x.high.clock,x.high.spot,x.high.fut],[20.002,'11:00:00.250',25124,25223]);
  assert.deepEqual([x.low.value,x.low.clock,x.low.spot,x.low.fut],[-31,'11:00:00.500',25106,25204]);
  assert.deepEqual([put.high.at,put.high.value,put.high.spot,put.high.fut,put.high.points],
    [x.low.at,31,x.low.spot,x.low.fut,-x.low.points]);
  assert.deepEqual([put.low.at,put.low.value],[x.high.at,-x.high.value]);
  assert.equal(X.create().restore(put,pub(T+5)),false,'a mirrored presentation is not a market record');
});
check('zero confirmed score counts, missing confidence does not; first exact tie wins',()=>{
  const tr=X.create();
  take(tr,T,40,{},'CE',0);
  assert.equal(tr.snapshot(),null);
  take(tr,T+1,0,{spot:null,fut_ltp:null},'PE');
  const x=tr.snapshot();
  take(tr,T+2,0);
  assert.deepEqual([tr.snapshot().high,tr.snapshot().low],[x.high,x.high]);
  assert.equal(x.high.value,0);
  assert.deepEqual([x.high.spot,x.high.fut],[null,null]);
  assert.ok(Object.isFrozen(x)&&Object.isFrozen(x.high)&&Object.isFrozen(x.low));
});
check('exact publication prices only; missing legs are never borrowed or derived',()=>{
  const cases=[
    [{spot_range:{age:5.001}},null,25222],
    [{fut_trade_stamp_s:T+1},25123,null],
    [{fut_ltp:null,fut:25900},25123,null],
    [{fut_age:6,spot:0},null,null],
    [{fut_trade_age_s:5.01,spot:Infinity},null,null],
    [{fut_trade_stamp_s:T-5.001,spot_range:null},null,null],
    [{spot_range:{age:5},fut_trade_age_s:5,fut_age:5,fut_trade_stamp_s:T-5},25123,25222]
  ];
  for(const [extra,spot,fut] of cases) {
    const x=take(X.create(),T,8,extra);
    assert.deepEqual([x.high.spot,x.high.fut],[spot,fut]);
  }
  const x=take(X.create(),open+1,9,{spot_range:{age:3},fut_trade_age_s:3,fut_trade_stamp_s:open-2});
  assert.deepEqual([x.high.spot,x.high.fut],[null,null],'opening values cannot come from pre-open prints');
});
check('pause, gaps, stale and out-of-order data cannot create an extreme',()=>{
  const tr=X.create();
  const first=take(tr,T,1);
  for(const extra of [{feed:'DOWN'},{phase:'CLOSED'},{blackout:{on:true}},{health:{lag_s:-5.1}},
    {health:{}},{conductor:{inputs:{paused:true}}},{pos:{unresolved:true}},{pos:{stale:true}},{pos:{adjustment:true}}])
    assert.deepEqual(take(tr,T+10,80,extra),first);
  assert.deepEqual(take(tr,T+9,90),first);
  take(tr,T+12,-5);
  const x=tr.snapshot();
  assert.equal(x.high.at,T);
  assert.equal(x.n,2);
  assert.deepEqual(take(tr,T+12,95),x);
  assert.deepEqual(take(tr,T-1,-92),x);
});
check('malformed or forged publications do not change saved records',()=>{
  const tr=X.create(), initial=take(tr,T,5);
  for(const extra of [{id:'anchor'},{quality:2},{budget:14},{points:0},{value:101},{value:Infinity},{quality:'1'}]) {
    const a=sample(T+3,6);
    Object.assign(a.rows[4],extra);
    tr.observe(pub(T+3),a);
    assert.deepEqual(tr.snapshot(),initial);
  }
  tr.observe(pub(T+4),sample(T+3,80));
  take(tr,T+6,70,{now:'2026-12-28 11:59:00'});
  take(tr,T+8,75,{now:'2026-12-29 11:00:08'});
  take(tr,T+10,100,{},'CALL');
  assert.deepEqual(tr.snapshot(),initial);
});
check('JSON restore after close preserves event prices, without aliases or future data',()=>{
  const x=copy(pair()), tr=X.create();
  assert.equal(tr.restore(x,pub(T+5)),false);
  assert.equal(tr.restore(x,pub(stop+1800,{feed:'DONE',phase:'CLOSED'})),true);
  const original=tr.snapshot();
  x.high.fut=26000;
  assert.equal(original.high.fut,25222);
  assert.equal(tr.restore(x,pub(stop+1801)),false,'existing high gained a different futures price');
  assert.deepEqual(tr.snapshot(),original);
});
check('impossible record counts, clocks and market sessions fail validation',()=>{
  const invalid=[
    x=>{x.first-=10; x.last+=10;},
    x=>{x.low.at=x.high.at; x.low.clock=x.high.clock;},
    x=>{x.high.clock='15:00:00.000';},
    x=>{x.low.at=stop; x.last=stop; x.low.clock='15:00:00.000';},
    x=>{x.first=open; x.high.at=open; x.high.clock='09:15:00.000';},
    x=>{x.high.spot=-1;}, x=>{x.low.fut=NaN;}, x=>{x.high.points+=1;},
    x=>{x.n=1;}, x=>{x.day='2026-12-27';}, x=>{x.expiry='2026-12-31';},
    x=>{x.mode='preview';}, x=>{x.v=0;}
  ];
  for(const change of invalid) {
    const x=copy(pair()), tr=X.create();
    change(x);
    assert.equal(tr.restore(x,pub(stop+1)),false,String(change));
    assert.equal(tr.snapshot(),null);
  }
});
check('no rollover leakage, including late publications from yesterday',()=>{
  const tr=X.create();
  take(tr,T,90);
  take(tr,open+86400,50);
  assert.equal(tr.snapshot(),null);
  const x=take(tr,T+86400,-7);
  assert.deepEqual([x.day,x.n,x.high.value,x.low.value],['2026-12-29',1,-7,-7]);
  take(tr,T+1,100);
  assert.deepEqual(tr.snapshot(),x);
  assert.equal(tr.restore(pair(),pub(stop)),false);
  assert.deepEqual(tr.snapshot(),x);
  tr.reset(); assert.equal(tr.snapshot(),null);
});
check('impossible calendar dates and reversed contract dates are rejected',()=>{
  for(const w0 of ['2026-13-99','2027-02-29','2026-12-27','invalid',null]) {
    const tr=X.create();
    take(tr,T,30,{w0});
    assert.equal(tr.snapshot(),null,String(w0));
  }
  const wrongDay='2026-02-30 11:00:00';
  const normalized=Date.parse('2026-03-02T11:00:00+05:30')/1000;
  assert.equal(take(X.create(),normalized,20,{now:wrongDay}),null);
});
check('post-close reload cannot accept an older in-window observation',()=>{
  const tr=X.create(), frozen=pair();
  assert.equal(tr.restore(copy(frozen),pub(stop+1800,{feed:'DONE',phase:'CLOSED'})),true);
  take(tr,T+20,-99);
  assert.deepEqual(tr.snapshot(),frozen);
});
console.log({passed,failed});
if(failed)process.exitCode=1;
