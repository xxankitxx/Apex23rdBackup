'use strict';
// Generated events only. Verify logging, cached file invalidation, encoding and delayed trade vectors.
const assert=require('node:assert/strict'),path=require('node:path'),os=require('node:os'),fs=require('node:fs');
const {rig,base,day}=require('./observer187.cjs');
const {encoder}=require('../apex/session_evidence.cjs');
{
  let tick=0n,step=0n;
  const r=rig({hrtime:()=>tick+=step});
  try{
    r.send(2,0);step=35000000n;r.send(4,1,{secret:'never-print-me'});step=0n;
    r.send(6,1.5);r.send(8,2);
  }finally{r.stop();}
  const line=r.err.find(l=>l.includes('work over'));
  assert.match(line,/slowest publication 245 ms · peak seq 4 stages ms 35\/35\/35\/35\/35\/35 \(encode\/write\/swap \d+\/\d+\/\d+\)/);
  assert.ok(line.length<420&&!r.err.join('').includes('never-print-me'));
  assert.equal(r.err.filter(l=>l.includes('slow publication')).length,0);
  assert.equal(r.rows().length,3);
  console.log('PASS 245 ms full update retained in summary with no per-event log');
}
{
  let tick=0n,step=0n;
  const r=rig({hrtime:()=>tick+=step});
  try{
    r.send(2,0);step=55000000n;r.send(4,.5);step=0n;r.send(6,1);
  }finally{r.stop();}
  const line=r.err.find(l=>l.includes('work over'));
  assert.match(line,/peak seq 4 stages ms 55\/55\/55\/-\/-\/-/);
  assert.ok(!line.includes('encode/write/swap'));
  console.log('PASS same-second peak does not borrow the last snapshot timings');
}
{
  const enc=encoder(),fact={description:'₹𝌆',s:'\u0001\ud800',price:0};
  for(const x of [-0,1e-7,1.25,1e23,NaN,Infinity,-Infinity,Number.MIN_VALUE,Number.MAX_VALUE]){
    fact.price=x;
    const r={rows:[{facts:fact,quality:x},{facts:fact,value:x}]};
    const frame={analysis:{oiFacts:fact,sellerFacts:fact},held:r,candidates:[['k',r]],worker:'w'};
    assert.equal(enc(frame).toString(),JSON.stringify(frame));
  }
  console.log('PASS shared and mutated facts encode identically, including unusual numbers');
}
{
  const disk=fs.mkdtempSync(path.join(os.tmpdir(),'apx-235-test-'));
  const side=path.join(disk,'side_watch_42006.json'),r=rig({disk});
  const set=offset=>fs.writeFileSync(side,JSON.stringify({day,made:base+offset,ok:true,calls:'clear'}));
  try{
    r.send(2,0);set(1);r.send(4,1);
    fs.unlinkSync(side);r.send(6,2);
    fs.writeFileSync(side,'{');r.send(8,3);set(4);r.send(10,4);
    const rows=r.rows();
    assert.deepEqual(rows.map(v=>v.input?.ages?.side),[null,0,null,undefined,0]);
    assert.equal(r.read().health.failures,0);
  }finally{r.stop();fs.rmSync(disk,{recursive:true,force:true});}
  console.log('PASS side data appears, disappears, breaks and recovers on real temporary disk');
}
{
  const r=rig(),key='NIFTY|OPT|2026-12-24|25000|CE';
  const pos={key,rr:'CE',strike:25000,src:'test',qty:65,t_in:base+1.1,trigger_t:base+.7,entry:100};
  try{
    for(const [i,t] of [0,.5,1,1.25,2,3].entries()){
      const b={day,made:base+t-.2,asof:'weights'+i,stream:'cash'};
      r.pipe.emit('line','anchors\t'+JSON.stringify(b));
      const heroes=[{rr:'CE',strike:25000,key,bid:100+i,ask:101+i,age_s:.1}];
      r.send(2*i+2,t,{heroes,pos:i===3||i===4?pos:null,trades:i===5?[{...pos,t_out:base+2.3,exit:104}]:[]});
    }
    const v=r.rows().flatMap(s=>s.vectors||[]).filter(x=>['before','signal','fill','sale'].includes(x.stage));
    assert.deepEqual(v.map(x=>[x.stage,x.stockWeights,x.ages?.stocks,x.quote?.bid]),[
      ['before','weights1',.2,101],['signal','weights2',.2,102],['fill','weights3',.2,103],['sale','weights4',.2,104]]);
  }finally{r.stop();}
  console.log('PASS dated breadth weights, ages and option prices survive delayed fill and sale records');
}
