'use strict';
// docs/194 3.1: a thin or shifting set of readings must look thin. The total itself does not change.   node tests/doc194_thin_call.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const js=fs.readFileSync(path.join(__dirname,'dashboard_169.cjs'),'utf8'),stop="test('AVWAP timing";
const {model,source}=new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {model,source}')(require,__dirname);
const E=model().ApexEvidence,plain=x=>JSON.parse(JSON.stringify(x)),ids=Object.keys(E.CALL.weights).filter(k=>E.CALL.weights[k]);
const call=(x,holding=true)=>{const rows=ids.map(id=>({id,label:id,x:x[id]??null,weight:1})),v=rows.filter(r=>r.x!=null);
  const total=100*v.reduce((n,r)=>n+r.x,0)/v.length;return {rows,n:v.length,of:9,holding,total,...E.callState(total,v.length,holding)};};
let fail=0;const test=(n,f)=>{try{f();console.log('ok  ',n);}catch(e){fail++;console.error('FAIL',n,'|',e.message.split('\n')[0]);}};
// the 11:06:54 put of 24 Dec as recorded at the fill: +39 on four answers
const put=call({evidence:.016,conditions:-.2,sidenow:.75,sidewatch:1});
test('the 11:06:54 put: +39, yet 2 for, 1 against, 5 silent, thin, and it could stand anywhere from -38 to +73',()=>{
  const d=E.callDepth(put);
  assert.equal(Math.round(put.total),39);assert.equal(put.bucket,'take');                    // the formula is untouched
  assert.deepEqual([d.up,d.down,d.neither,d.missing,d.thin],[2,1,1,5,true]);
  assert.deepEqual([Math.round(d.lo),Math.round(d.hi)],[-38,73]);
});
test('answered but neither way is not support: eight answers with three sides is still thin; four sides is not',()=>{
  const x={evidence:0,forecast:.04,conditions:0,books:0,desks:0,sidenow:1,sidewatch:1,premium:.5};
  assert.equal(E.callDepth(call(x)).thin,true);assert.equal(E.callDepth(call({...x,books:.4})).thin,false);
});
test('an opponent leaving lifts the total: the lift is named; a market move with the same readings is not',()=>{
  const a=call({evidence:.2,sidenow:.5,sidewatch:1,forecast:-.8}),b=call({evidence:.2,sidenow:.5,sidewatch:1});
  const m=E.callMoved(a,b);assert.ok(b.total>a.total);assert.equal(Math.round(m.by),Math.round(b.total-a.total));
  assert.deepEqual(plain([m.left,m.joined]),[['forecast'],[]]);
  assert.equal(E.callMoved(a,call({evidence:-1,sidenow:-1,sidewatch:-1,forecast:-.8})),null);
  // both at once: only the membership part is reported
  const c=call({evidence:.6,sidenow:.5,sidewatch:1});assert.ok(Math.abs(E.callMoved(a,c).by-m.by)<1e-9);
});
test('the first screen shows the marks, THIN and the reason of the move, in under seven words',()=>{
  const s=source('insights.js');
  assert.match(s,/pips\(c\)\+movedMark\(\)\+`<small>total of/);assert.match(s,/>THIN</);
});
process.exitCode=fail?1:0;
