'use strict';
// Generated publications only. The clock, swap retries and disk are in memory.
const assert=require('node:assert/strict'),path=require('node:path');
const {rig}=require('./observer187.cjs');
const old=process.argv[2]?require(path.resolve(process.argv[2],'tests/observer187.cjs')).rig:null;

// Intercept only the first write of an optimized envelope. A malformed
// opening byte must never reach current.json, even on the first attempt.
function observe(run,fault){
  const write=Buffer.prototype.write,stringify=JSON.stringify;
  const plain=[],quick=[];
  let seq;
  try{
    JSON.stringify=function(v,...args){
      if(v?.version===1&&v.health?.sequence&&v.journal)plain.push(v.health.sequence);
      return stringify(v,...args);
    };
    Buffer.prototype.write=function(s,offset,...args){
      const n=write.call(this,s,offset,...args);
      if(offset===0&&s.startsWith('{"version":1,"build":')){
        quick.push(seq);
        if(fault==='throw')throw Error('generated encoding error');
        if(fault==='corrupt')this[0]=33;
      }
      return n;
    };
    const result=run(n=>{seq=n;});
    return {...result,plain,quick};
  }finally{
    Buffer.prototype.write=write;
    JSON.stringify=stringify;
  }
}
function startup(make,mark=()=>{}){
  const r=make({timers:true}),snapshots=[];
  try{
    // One second short of the ten-minute recheck, exactly due, then warm.
    for(const [seq,t] of [[2,0],[4,1],[6,2],[8,599],[10,600],[12,601]]){
      mark(seq);
      r.send(seq,t);
      const {health:h}=r.read();
      assert.equal(h.sequence,seq);
      assert.equal(h.failures,0);
      assert.equal(h.skipped,0);
      snapshots.push(r.stored.get(r.snap));
    }
    return {snapshots,errors:r.err.filter(x=>x.includes('snapshot encoder'))};
  }finally{r.stop();}
}
const ok=observe(mark=>startup(rig,mark));
assert.deepEqual(ok.plain,[2,10]);
assert.deepEqual(ok.quick,[2,4,6,8,10,12]);
assert.deepEqual(ok.errors,[]);
if(old)assert.deepEqual(ok.snapshots,startup(old).snapshots);
for(const fault of ['corrupt','throw']){
  const x=observe(mark=>startup(rig,mark),fault);
  assert.deepEqual(x.plain,[2,4,6,8,10,12]);
  assert.deepEqual(x.quick,[2]);
  assert.equal(x.errors.length,1);
  assert.match(x.errors[0],fault==='throw'?/encoder stopped/:/encoder differs/);
  assert.deepEqual(x.snapshots,ok.snapshots);
}

function blocked(make){
  const r=make({timers:true});
  try{
    r.denials=3;
    r.send(2,0);
    assert.ok(!r.stored.has(r.snap));
    const stale=r.queue.slice();
    r.send(4,1);
    for(const h of stale)h.fn(); // even a late retry cannot replace the newer snapshot
    assert.equal(r.read().health.sequence,4);
    r.denials=100;
    r.send(6,2);
    r.runTimers();
    assert.equal(r.read().health.sequence,4);
    r.denials=0;
    r.send(8,3,{},7); // stale, received
    r.send(12,8);     // sequence 10 never received
    const h=r.read().health;
    assert.equal(h.sequence,12);
    assert.equal(h.failures,1);
    assert.equal(h.snapshotFailures,1);
    assert.equal(h.ageRejected,1);
    assert.equal(h.gaps,1);
    assert.equal(h.skipped,2);
    assert.deepEqual(r.rows().map(x=>x.sequence),[2,4,6,12]);
    return r.stored.get(r.snap);
  }finally{r.stop();}
}
const recovered=blocked(rig);
if(old)assert.equal(recovered,blocked(old));
console.log('PASS first plain snapshot, optimized checks, permanent fallback, swap retries and delivery counters');
