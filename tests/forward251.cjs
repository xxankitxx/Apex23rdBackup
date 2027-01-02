'use strict';
// Individual generated publications. No subscriptions, clock changes, engine or disk.
const assert=require('node:assert/strict');
const {input,settings}=require('./premium232.cjs');
const {base,day}=require('./observer187.cjs');
global.window={evidenceObserver:true};
for(const file of ['insight-levels','insight-flows','insight-research','discovery234','execution234','forward234'])
  require('../apex/static/'+file+'.js');
const create=()=>window.ApexForward234.create(settings);
function publish(obs,i,{signal=false,alter=()=>{},sequence=false}={}){
  const {s,packet}=input(i);
  alter(s,packet.anchors.context);
  window.niftyBreadth=[packet];
  const breakout=signal?{rr:'CE',strike:25000,signal:s.published_s,econ:{why:'fixture'}}:null;
  return obs.step(s,null,{},false,breakout,sequence);
}
// This is the actual quote path. Do not rely on fake receipts for the identity check.
function bought(){
  const obs=create();
  assert.equal(publish(obs,0,{signal:true}).rows[0].kind,'signal');
  assert.equal(publish(obs,1).rows[0].kind,'entry');
  return obs;
}
function through(obs){
  for(let i=2;i<=61;i++)assert.equal(publish(obs,i).rows.length,0);
}
{
  const obs=bought();through(obs);
  const {rows}=publish(obs,62,{alter(s,c){
    // Genuine off-band quote with the same canonical key, expiry and generation.
    s.atm+=200;s.heroes=[];
    const d=c.depth['25000|CE'];
    c.terms={[day]:{'25000|CE':[100,100.25,d.received]}};
  }});
  assert.equal(rows[0]?.identity,'expiryDepth');
  assert.equal(rows[0].instrument,null);
  assert.ok(Number.isFinite(rows[0].net));
}
{
  const obs=bought();through(obs);
  const changed=s=>s.heroes[0].id=77;
  assert.equal(publish(obs,62,{alter:changed}).rows.length,0);
  const {rows}=publish(obs,64,{alter:changed});
  assert.equal(rows[0].net,null);
  assert.equal(rows[0].due,base+61);
  assert.match(rows[0].why,/Instrument/);
}
for(const alter of [s=>delete s.blackout,s=>delete s.reconnects,s=>s.conductor.inputs={paused:true},
    s=>s.health.lag_s=6,s=>s.feed='LOST',s=>s.w0='2027-01-05',s=>s.blackout.gaps_today++]){
  const obs=bought(),{rows}=publish(obs,2,{alter});
  const missing=rows.filter(r=>r.kind==='outcome');
  assert.deepEqual(missing.map(r=>r.h),[60,180]);
  assert.ok(missing.every(r=>r.net===null&&r.gap));
  assert.ok(rows.some(r=>r.kind==='reset'&&r.checks.length));
}
for(const alter of [s=>s.fut_trade_age_s=1,s=>s.fut_trade_stamp_s=s.published_s+1,
    s=>s.fut_trade_stamp_s=null,s=>s.fut_age=4,s=>s.fut_ltp=0]){
  const obs=bought();
  assert.equal(publish(obs,2,{signal:true,alter}).x.pauses,1);
  for(let i=3;i<=61;i++)publish(obs,i);
  const {rows}=publish(obs,62);
  assert.ok(rows[0].gap&&rows[0].failed.length&&Number.isFinite(rows[0].net));
}
{
  const obs=create(),restart=create();
  const prior=publish(obs,0,{signal:true}).rows[0];
  const carry=obs.checkpoint();
  const lost=restart.resume({at:base,carry});
  assert.equal(lost[0].id,prior.id);assert.equal(lost[0].kind,'miss');
  assert.equal(publish(restart,1,{signal:true}).x.duplicates,1);
  assert.ok(publish(restart,2,{sequence:true,signal:true}).rows.every(r=>r.kind!=='signal'));
  assert.ok(publish(restart,60,{signal:true}).rows.some(r=>r.kind==='signal'));
  assert.throws(()=>create().resume({at:base-1,carry}));
}
console.log('PASS independent endpoint identity, guard failures, interruption and 60-second restart suppression');
