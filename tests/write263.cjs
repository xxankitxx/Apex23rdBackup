'use strict';
// Repeated synthetic snapshots. Count allocations in test-only copies.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
function arm(root,prior){
  const script=path.resolve(root,'apex/session_evidence.cjs');
  let source=fs.readFileSync(script,'utf8');
  const marker=prior?'seen.set(o,[from,n]);':'pair=[from,n];';
  assert.equal(source.split(marker).length,2);
  source=source.replace(marker,'counter.allocations++;'+marker);
  const m={exports:{}},counter={allocations:0};
  new Function('require','module','counter',source)(require,m,counter);
  return {counter,encode:m.exports.encoder(),bound:m.exports.boundedSnapshot};
}
const current=arm(path.resolve(__dirname,'..'),false),prior=process.argv[2]?arm(process.argv[2],true):null;
const arms=prior?[prior,current]:[current];
const shared={value:0,note:'quote " ₹ \\ \ud800'};
function reading(i){
  return {rows:[{id:'anchor',i},shared,{id:'flow',bid:i},...tail],strike:i+25000};
}
const tail=[{id:'oi',value:0},{id:'structure',level:1},{id:'sellers',facts:{tables:[]}}];
let checks=0;
function check(size,compact=false){
  shared.value++;tail[0].value=shared.value/10;
  const pack={analysis:{oiFacts:shared},candidates:Array.from({length:size},(_,i)=>[String(i),reading(i)]),worker:'last'};
  const expected=Buffer.from(JSON.stringify(pack));
  for(const a of arms){
    const bytes=compact?a.bound({...pack,studies:'₹'.repeat(501000)},a.encode,[],false,expected.length):a.encode(pack);
    assert.ok(expected.equals(bytes),'snapshot '+checks);
  }
  checks++;
}
check(8);
const warm=current.counter.allocations;
for(let j=0;j<120;j++)check(8);
assert.equal(current.counter.allocations,warm);
const counts=arms.map(a=>a.counter.allocations);
if(prior)assert.equal(counts[0],121*warm);
for(const size of [0,3,8,150,150,7,1])check(size);
check(8,true);
const cycle={};cycle.me=cycle;
for(const a of arms)assert.throws(()=>a.encode({analysis:{oiFacts:shared},cycle}),TypeError);
check(8);
console.log(JSON.stringify({checks,counts,afterOverflow:current.counter.allocations}));
