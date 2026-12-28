'use strict';
// Pure factor fixtures. No market inputs, engine, clocks, tapes or price history.
const assert=require('node:assert/strict');
global.window={};require('../apex/static/insight-model.js');
const E=window.ApexEvidence, keys=['anchor','stocks','flow','position','structure','sellers'];
function score(points,options={}){
  const raw={};
  keys.forEach((k,i)=>{
    const q=options.q?.[i]??1;
    raw[k]={value:q?100*(points[i]??0)/E.budgets[i]/q:null,quality:q};
  });
  raw.anchor.confirmation=options.confirm;
  if(options.overlap)raw.flow.overlap=options.overlap;
  return E.assess(raw,options.essential??true,options.pending??true);
}
let checks=0;
const test=(desc,fn)=>{fn();checks++;console.log('ok',desc)};
const mixed='Mixed',forIt='Well supported',against='Poorly supported',thin='Insufficient evidence';
test('AVWAP timing, strict benchmark and mirrored evidence remain separate',()=>{
  for(const sign of [-1,1]){
    const pts=[8,8,10,0,0,0].map(v=>v*sign);
    const x=score(pts),y=score(pts,{pending:false,confirm:-sign});
    assert.equal(x.grade,sign>0?forIt:against);
    assert.equal(x.grade,y.grade);assert.equal(y.counter,true);assert.equal(x.strictGrade,mixed);
    assert.equal(x.pending,true);assert.equal(x.gradeVersion,2);
    assert.equal(x.score,26*sign);assert.equal(x.coverage,100);
    assert.ok(E.supportText(x).includes('queue'));
    assert.equal(E.gradeChecks(x)&8,8);
  }
});
test('the legacy absolute 35 point boundary has not moved',()=>{
  assert.equal(score([10,10,15],{pending:false}).strictGrade,forIt);
  assert.equal(score([10,10,14.999],{pending:false}).strictGrade,mixed);
  assert.equal(score([10,10,15]).strictGrade,mixed);
});
test('tiny consensus, a single loud factor and a duplicated theme cannot qualify',()=>{
  for(const p of [[.1,.1,.1,.1,0,.1],[0,0,30],[15,0,0,0,7.5],[0,0,0,12,0,8]]){
    const b=score(p);assert.equal(b.grade,mixed);assert.ok(b.support.without<35);
  }
});
test('strict 3:1 equality and just above',()=>{
  const x=score([10,5,5,10,-5,-5]),y=score([10,5,5,10,-5,-4.999]);
  assert.equal(x.support.clear,false);assert.equal(x.grade,mixed);assert.equal(y.grade,forIt);
});
test('removal threshold equality, opposing inputs within a group, and scale floor',()=>{
  assert.equal(score([5,5.5,15]).grade,forIt);
  assert.equal(score([5,5.49,15]).grade,mixed);
  assert.equal(score([15,8,14,0,-4]).support.driver,'queue');
});
test('missing capacity uses physically possible structure half and rejects a fragile consensus',()=>{
  const x=score([6,6,6],{q:{4:0}}), y=score([6,6,6],{q:{1:.25}});
  assert.equal(x.support.missing,7.5);assert.equal(x.support.adverse,35);assert.equal(x.grade,forIt);
  assert.equal(y.grade,mixed); // invalid single row loses its contribution, with enough coverage left to grade
  const z=score([6,6,6],{q:{0:.5,4:0}});
  assert.equal(z.score,18);assert.equal(z.grade,mixed);assert.ok(z.support.adverse<35);
});
test('coverage, quote and queue gates are never bypassed',()=>{
  for(const opt of [{essential:false},{q:{2:0}},{q:{3:0,4:0}}]){
    const r=score([10,10,15],opt);assert.equal(r.grade,thin);assert.equal(r.score,null);
  }
});
test('the live explanation separates directional margin and setup from win rate',()=>{
  const r=score([8,8,10]);
  assert.match(E.supportText(r),/35%/);
  assert.doesNotMatch(E.supportText(r),/probability|chance|win rate/i);
  assert.match(E.supportText(score([0,0,30])),/dependent on queue/);
});
console.log(checks+' groups passed');