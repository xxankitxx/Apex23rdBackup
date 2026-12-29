'use strict';
// Generated 4 Hz publications through the observer's real line handler and disk
// journals. No engine, feed, historical data, browser, network or live files.
const assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {rig,base}=require('../../tests/observer187.cjs');
const {input,settings}=require('../../tests/premium232.cjs');
const keys=['srPaper','srPaperWeighted','srLevel','srAgree','srTrap','labExpansion','labContinuation','labProtection'];
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'apex-load233-'));
const times=[];
let r;
try{
  r=rig({env:{APEX_SR_PAPER:JSON.stringify(settings)},disk:dir});
  const count=1201;
  let checkpoints=0;
  for(let i=0;i<count;i++){
    const offset=i/4;
    const {s,packet}=input(offset,{price:100+Math.sin(i/10),f:offset*.3+5*Math.sin(i/50)});
    const row=s.heroes[0];
    for(let j=1;j<150;j++){
      const strike=25000+(Math.floor(j/2)-(j>=76?75:0))*50;
      s.heroes.push({...row,id:j+2,strike,rr:j%2?'PE':'CE',delta:j%2?-.55:.55});
    }
    const t=process.hrtime.bigint();
    r.pipe.emit('line','anchors\t'+JSON.stringify(packet));
    r.send(2*(i+1),offset,s);
    times.push(Number(process.hrtime.bigint()-t)/1e6);
    if(i%4===0){
      const snap=r.read();
      assert.equal(snap.at,base+offset);
      assert.equal(snap.health.failures,0);
      assert.equal(snap.premium.seen,i+1);
      assert.equal(snap.srObserver.publications,i+1);
      for(const field of ['gapCount','publicationGaps','guardCount','rejected'])
        assert.equal(snap.srObserver[field],0,field);
      for(const key of keys){
        assert.equal(snap[key]?.at,snap.at,key);
        assert.ok(!snap[key].disabled,key);
      }
      checkpoints++;
    }
  }
  assert.ok(r.err.some(line=>line.includes('paper accounts 8/8 verified')));
  const rows=r.rows().length;
  assert.equal(rows,checkpoints);
  times.sort((a,b)=>a-b);
  const pct=p=>+times[Math.floor((times.length-1)*p)].toFixed(3);
  console.log(JSON.stringify({publications:count,options:150,accounts:keys.length,checkpoints,rows,
    handler_ms:{p50:pct(.5),p95:pct(.95),p99:pct(.99),max:pct(1)}}));
}finally{
  r?.stop();
  fs.rmSync(dir,{recursive:true,force:true});
}
