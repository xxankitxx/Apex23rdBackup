// Unit checks with fabricated score records only. No engine, archive, live endpoint or tape.
'use strict';
const assert=require('node:assert/strict');
global.window={};
require('../../../apex/static/insight-extremes.js');
const {create,view}=window.ApexExtremes;
const DAY='2026-12-24';
function frame(clock,value=10,side='CE',day=DAY){
  const at=Date.parse(day+'T'+clock+'+05:30')/1000;
  return [{mode:'live',now:day+' '+clock.slice(0,8),published_s:at,phase:'CTS',feed:'LIVE',
    w0:'2026-12-29',health:{lag_s:.2},spot:25000,spot_range:{age:0},fut_ltp:25045,fut_age:0,
    fut_trade_stamp_s:at,fut_trade_age_s:0,fut:9999},
  {side,at,rows:[null,null,null,null,{id:'structure',budget:15,value,quality:.5,points:15*.5*value/100}]}];
}
const see=(t,...args)=>t.observe(...frame(...args));
const c=create();
for(const h of ['09:14:59.999','09:15:00'])assert.equal(see(c,h),null);
const start=see(c,'09:15:00.001',-4);
assert.equal(start.n,1);
assert.equal(start.low.clock,'09:15:00.001');
assert.equal(start.high,start.low);
const at=see(c,'09:15:00.002',-10,'PE');
assert.equal(at.high.value,10);
assert.equal(at.high.points,.75);
assert.equal(at.high.spot,25000);
assert.equal(at.high.fut,25045);
assert.equal(start.high.value,-4);
assert.equal(see(c,'09:15:00.002',90),at);
assert.equal(see(c,'09:15:00.001',90),at);
const [s,a]=frame('09:30:00',10);
s.spot=26000;a.strike=25400;
assert.equal(c.observe(s,a).high,at.high);
const [bad,q]=frame('10:30:00',-30);
bad.spot_range.age=6;bad.fut_trade_age_s=7;
const low=c.observe(bad,q).low;
assert.equal(low.spot,null);
assert.equal(low.fut,null);
assert.equal(see(c,'11:00:00',-30).low,low);
const r=see(c,'14:59:59.999',80);
assert.equal(r.high.clock,'14:59:59.999');
for(const h of ['15:00:00','15:00:00.001','15:45:00'])assert.equal(see(c,h,98),r);
assert.equal(r.n,6);
assert.equal(view(r,'PE').high.value,30);
assert.equal(view(r,'PE').low.value,-80);
assert.equal(view(r,'PE').low.spot,25000);
assert.equal(view(r,'PE').high.at,low.at);
assert.equal(view(r,'PE').high.points,2.25);
assert.equal(view(r,'CE'),r);
assert.ok(Object.isFrozen(r)&&Object.isFrozen(r.high)&&Object.isFrozen(r.low));
const post=frame('15:45:01')[0];
const frozen=create();
assert.equal(frozen.restore(start,post),true);
assert.deepEqual(see(frozen,'14:59:59',30),start);
const restored=create(),copy=JSON.parse(JSON.stringify(r));
assert.equal(restored.restore(copy,post),true);
copy.low.value=42;
assert.deepEqual(restored.snapshot(),r);
assert.equal(restored.restore(start,post),false);
assert.equal(restored.restore({...r,high:{...r.high,spot:9}},post),false);
assert.equal(create().restore({...r,n:2},post),false);
assert.equal(create().restore({...r,expiry:'2026-12-32'},{...post,w0:'2026-12-32'}),false);
assert.equal(create().restore(view(r,'PE'),post),false);
assert.equal(create().restore(r,frame('14:50:00')[0]),false);
for(const altered of [{n:0},{n:1},{day:'2026-12-23'},{mode:'preview'},{expiry:'2026-12-30'},
    {high:{...r.high,value:Infinity}},{low:{...low,fut:-1}},{high:{...r.high,clock:'15:00:00'}},
    {low:{...low,points:3}},{high:low,low:r.high}]){
  assert.equal(create().restore({...r,...altered},post),false);
}
for(const h of ['09:14:59.999','09:15:00.000','15:00:00.000','15:00:00.001']){
  const t=frame(h)[0].published_s,p={...start.high,clock:h,at:t};
  assert.equal(create().restore({...start,first:t,last:t,high:p,low:p},post),false);
}
assert.equal(see(restored,'09:15:00',5,'CE','2026-12-25'),null);
assert.equal(restored.snapshot(),null);
assert.equal(see(restored,'09:15:01',5,'CE','2026-12-25').n,1);
assert.equal(restored.restore(r,post),false);
const [roll,ar]=frame('09:15:02',5,'CE','2026-12-25');
roll.w0='2027-01-05';
assert.equal(restored.observe(roll,ar).n,1);
assert.equal(restored.snapshot().expiry,roll.w0);
restored.reset();assert.equal(restored.snapshot(),null);
for(const override of [{blackout:{on:true}},{conductor:{inputs:{paused:true}}},{health:{lag_s:6}},
    {health:{lag_s:-6}},{phase:'CLOSED'},{feed:'DONE'},{feed:'OFF'},{published_s:0},{pos:{stale:true}}]){
  const [s,a]=frame('09:15:10');
  assert.equal(create().observe({...s,...override},a),null);
}
for(const override of [{quality:0},{value:NaN},{points:99},{id:'anchor'},{budget:10}]){
  const [s,a]=frame('10:30:10');
  Object.assign(a.rows[4],override);
  assert.equal(create().observe(s,a),null);
}
for(const override of [{fut_trade_stamp_s:1},{fut_trade_stamp_s:post.published_s},{fut_age:6},
    {fut_trade_age_s:null},{fut_ltp:null},{fut_trade_stamp_s:null}]){
  const [s,a]=frame('12:30:18',0);
  const high=create().observe({...s,...override},a).high;
  assert.equal(high.fut,null);assert.equal(high.spot,25000);assert.equal(high.value,0);
}
const [spotMissing,aligned]=frame('11:31:00');
const [invalid,invalidA]=frame('11:31:00',5,'CE','2026-02-30');
assert.equal(create().observe(invalid,invalidA),null);
delete spotMissing.spot;
assert.equal(create().observe(spotMissing,aligned).high.spot,null);
assert.equal(create().observe(spotMissing,{...aligned,at:aligned.at-1}),null);
console.log('PASS S/R extrema: IST open interval, frozen close, pair changes, ties, freshness, snapshots, restore and rollover.');
