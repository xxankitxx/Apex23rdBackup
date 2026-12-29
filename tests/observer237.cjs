'use strict';
// Private public-state fixtures. Exercise the exact lifetime of the observer maps.
const assert=require('node:assert/strict');
const {rig,base,day}=require('./observer187.cjs');
const {input,settings}=require('./premium232.cjs');
{
  const r=rig({env:{APEX_SR_PAPER:JSON.stringify(settings)}});
  const w=global.window, leg={key:'NIFTY|OPT|'+day+'|25000|CE',rr:'CE',strike:25000,expiry:day};
  try{
    const {s,packet}=input(1);
    w.niftyBreadth=[packet];
    const quote=(v,cash=100000,after=base)=>w.ApexResearch.shadowQuote(v,leg,after,cash);
    const uncached=quote(s);
    assert.equal(uncached.qty,975);
    const batch=w.observerInputs={state:s};
    const once=w.ApexFlows.heroRows(s);
    assert.equal(w.ApexFlows.heroRows(s),once);
    assert.deepEqual(quote(s),uncached);
    const checked=batch.quotes;
    assert.equal(checked.size,1);
    assert.equal(quote(s,16000).qty,130,'cash must not be shared between accounts');
    assert.match(quote(s,100000,base+1).why,/new quote/);
    const sale=w.ApexResearch.shadowQuote(s,{...leg,qty:65},base,0);
    assert.equal(sale.qty,65);assert.equal(sale.price,100);
    assert.equal(batch.quotes,checked);
    assert.equal(w.ApexLevels.source(s),batch.source);
    const duplicate={...s,heroes:[...s.heroes,{...s.heroes[0]}]};
    assert.match(quote(duplicate).why,/unique/);
    assert.equal(quote(s).qty,975);
    const stale={...s,pos:{...leg,id:2,qty:65,t_in:base,mark_stale:true}};
    w.observerInputs={state:stale};
    const rows=w.ApexFlows.heroRows(stale);
    w.ApexFlows.prepare(stale);
    assert.equal(rows.get('25000CE'),s.heroes[0],'stale held exclusion cannot mutate published peers');
    w.observerInputs=null;
    // The same state object with changed contents, outside the synchronous
    // observer, must perform fresh validation on the next call.
    s.heroes.push({...s.heroes[0]});
    assert.match(quote(s).why,/unique/);
    s.heroes.pop();
    r.pipe.emit('line','anchors\t'+JSON.stringify(packet));
    r.send(2,1,s);
    assert.equal(w.observerInputs,null);
    r.send(4,1.25,input(1.25).s);
    assert.equal(w.observerInputs,null,'same-second early return');
    const read=w.ApexLevels.source;
    w.ApexLevels.source=()=>{throw Error('isolated failure');};
    r.send(6,2,input(2).s);
    assert.equal(w.observerInputs,null,'error path');
    assert.ok(r.err.some(v=>v.includes('isolated failure')));
    w.ApexLevels.source=read;
    r.send(8,3,input(3).s);
    assert.equal(r.read().at,base+3);
  }finally{r.stop();}
  console.log('PASS one-publication validation, account prices, held exclusions, duplicates and recovery');
}
{
  let tick=1n,step=0n;
  const r=rig({hrtime:()=>tick+=step});
  try{
    r.pipe.emit('line','anchors\t{}');
    step=35000000n;r.send(2,0);
    step=6000000n;r.send(4,1);
    step=0n;r.send(6,2);
  }finally{r.stop();}
  const report=r.err.find(v=>v.includes('work over'));
  assert.match(report,/slowest publication 245 ms · peak seq 2/);
  assert.match(report,/after first 42.0 ms · peak seq 4/);
  assert.match(report,/states >=20\/40\/200 ms 2\/2\/1/);
  console.log('PASS cold startup and later slowest state remain separately visible');
}
