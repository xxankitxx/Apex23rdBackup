'use strict';
// Generated publications, no clock, worker, or disk writes. Optional argument
// selects a frozen observer for independent byte and work comparisons.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const current=require('../apex/session_evidence.cjs');
const prior=process.argv[2]?require(path.resolve(process.argv[2],'apex/session_evidence.cjs')):null;
const w={evidenceObserver:true};
for(const name of ['levels','stocks','flows','model','research']){
  const file=path.join(__dirname,'../apex/static/insight-'+name+'.js');
  new Function('window',fs.readFileSync(file,'utf8'))(w);
}
const calc=w.ApexEvidence.create(),history=w.ApexResearch.create();
const arms=[prior,current].filter(Boolean).map(m=>({encode:m.encoder(w.ApexResearch.origin),chars:0,writes:0}));
let checks=0,bytes=0;
function check(p,measure=false){
  const expected=Buffer.from(JSON.stringify(p));
  for(const arm of arms){
    const stringify=JSON.stringify,write=Buffer.prototype.write;
    let view;
    try{
      if(measure){
        JSON.stringify=function(...args){
          const s=stringify(...args);
          arm.chars+=s?.length||0;
          return s;
        };
        Buffer.prototype.write=function(...args){arm.writes++;return write.apply(this,args);};
      }
      view=arm.encode(p);
    }finally{JSON.stringify=stringify;Buffer.prototype.write=write;}
    assert.ok(view.equals(expected),'snapshot '+checks);
  }
  checks++;bytes+=expected.length;
}
for(let i=0;i<96;i++){
  const {s,packet}=input(-2120+i,{price:100,f:i/7,extra:{champion:'conductor',trades:[]}});
  enrich(s,packet,150,i,1);
  w.niftyBreadth=[packet];w.observerInputs={state:s};
  const f=calc.next(s,'CE',null,2*i+2,'generated');
  const p={journal:calc.journal(),analysis:history.sample(s,f,packet),candidates:[...f.candidates]};
  assert.ok(p.candidates.length>1);
  check(p,true);
  check({...p,held:f.current,candidates:[]});
}
if(prior){
  assert.ok(arms[1].chars<arms[0].chars);
  assert.ok(arms[1].writes<arms[0].writes);
}
// A shared first table cannot stand in for the whole list. The other
// rows, badges, and even the same object on a later publication may differ.
const a={title:'\ud800 · ₹ " \n',rows:[[0,null,NaN]]},b={title:'B'},c={title:'C'};
const left={badges:['left'],tables:[a,b],side:1},right={side:-1,tables:[a,c],badges:['right']};
const reading=facts=>({rows:[{id:'position',facts}]});
const p={analysis:{oiFacts:left},candidates:[['CE',reading(left)],['PE',reading(right)]],worker:'last'};
for(const tables of [[a,c],[b,a,b],[a,null,undefined,Infinity,c],[c,a],[],null]){
  right.tables=tables;
  a.rows[0][0]++;
  check(p);
}
right.tables=[a,c];
const cycle={};cycle.self=cycle;
right.tables.push(cycle);
for(const arm of arms)assert.throws(()=>arm.encode(p),TypeError);
right.tables.pop();check(p);
const expected=Buffer.from(JSON.stringify(p));
for(const arm of arms){
  const extra={studies:'₹'.repeat(400000),...p};
  assert.ok(current.boundedSnapshot(extra,arm.encode,[],false,expected.length).equals(expected));
  assert.deepEqual(extra,p);
}
check(p);
console.log(JSON.stringify({checks,bytes,measured:96,arms}));
