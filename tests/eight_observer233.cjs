'use strict';
// Generated inputs only. The standalone Python test exercises actual worker restarts.
const assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {rig,base,day}=require('./observer187.cjs');
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'apex-eight-'));
const settings={start:100000,stop:10,target:20,hold:1800,entry:'09:25',zeroEnd:'14:45',zeroFlat:'15:00',flat:'15:40'};
const env={APEX_SR_PAPER:JSON.stringify(settings)};
const accounts=['srPaper','srPaperWeighted','srLevel','srAgree','srTrap','labExpansion','labContinuation','labProtection'];
function structure(s){
  const row={id:'structure',budget:15,value:45,quality:.8,points:5.4,
    reactions:{FUT:{support:{level:25000,strength:70,count:2},resistance:null}}};
  return {side:'CE',at:s.published_s,rows:[null,null,null,null,row]};
}
const r=rig({env,disk:dir,structure});
function send(seq,time,fut,bid=100){
  const t=base+time,ask=bid+1,qty=4000,expiry='2026-12-24';
  const depth={stamp:t-.04,received:t-.04,bids:[[bid,qty]],asks:[[ask,qty]]};
  const anchors={day,expiry,generation:0,made:t-.02,context:{depth:{'25000|CE':depth}}};
  r.pipe.emit('line','anchors\t'+JSON.stringify({day,made:t-.02,anchors}));
  r.send(seq,time,{phase:'CTS',w0:expiry,lot_size:65,slice_limit:1755,fut_ltp:fut,fut_age:.04,
    fut_trade_stamp_s:t-.04,fut_trade_age_s:.04,spot:24980,spot_range:{age:.04},book:{capital_exact:100000},
    heroes:[{strike:25000,rr:'CE',id:2,bid,ask,bqty:qty,aqty:qty,age_s:.04,depth_age_s:.04,depth_bid:bid,depth_bqty:qty}]});
  const snap=r.read();
  assert.equal(snap.at,t,'the book update must reach the snapshot before the next second');
  assert.equal(snap.health.failures,0,r.err.join(' '));
  assert.equal(snap.analysis.counts.n,1);
  assert.ok(accounts.every(key=>snap[key].at===snap.at&&!snap[key].disabled));
  return snap;
}
try{
  send(2,0,25010);
  const buy=send(4,.2,25002);
  assert.equal(buy.srLevel.pending.action,'buy');
  assert.equal(buy.srAgree.pending.action,'buy');
  const held=send(6,.4,25002);
  assert.equal(held.srLevel.pos.qty,975);assert.equal(held.srAgree.pos.qty,975);
  const sell=send(8,.6,25003,124);
  assert.equal(sell.srLevel.pending.action,'sell');
  const sold=send(10,.8,25003,123);
  assert.equal(sold.srLevel.closed,1);assert.equal(sold.srAgree.closed,1);
  assert.equal(sold.srObserver.publications,5);assert.equal(sold.premium.seen,5);
  assert.equal(r.rows().length,1,'one row per market second even when paper execution changes');
}finally{r.stop();fs.rmSync(dir,{recursive:true,force:true});}
const q=rig({timers:true}),wait=Atomics.wait;
try{
  Atomics.wait=()=>{throw Error('an evidence retry must not block the next publication');};
  q.send(2,0);
  q.denials=3;
  q.send(4,1);assert.equal(q.read().at,base);
  q.runTimers(4);
  assert.equal(q.read().at,base+1);
  assert.equal(q.read().health.snapshotFailures,0);
  assert.equal(q.rows().length,2);
}finally{Atomics.wait=wait;q.stop();}
console.log('PASS all eight snapshots, same-second buy/sell, one detail sample and nonblocking lock retry');
