'use strict';
// Synthetic publications only. Supply a frozen source directory to compare
// the encoding work on the very same objects. No timers or market files.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const current=require('../apex/session_evidence.cjs');
const prior=process.argv[2]?require(path.resolve(process.argv[2],'apex/session_evidence.cjs')):null;
const w={evidenceObserver:true};
for(const name of ['levels','stocks','flows','model','research']){
  const file=path.join(__dirname,'../apex/static/insight-'+name+'.js');
  new Function('window',fs.readFileSync(file,'utf8'))(w);
}
const arms=[prior,current].filter(Boolean).map(m=>({encode:m.encoder(w.ApexResearch.origin),
  bound:m.boundedSnapshot,chars:0,writes:0}));
let checks=0,bytes=0,shared=0,measured=0;
function check(p,measure=false){
  const expected=Buffer.from(JSON.stringify(p));
  for(const arm of arms){
    const stringify=JSON.stringify,write=Buffer.prototype.write;
    try{
      if(measure){
        JSON.stringify=function(...args){
          const s=stringify(...args);
          arm.chars+=s?.length||0;
          return s;
        };
        Buffer.prototype.write=function(...args){arm.writes++;return write.apply(this,args);};
      }
      assert.ok(arm.encode(p).equals(expected),'publication '+checks);
    }finally{JSON.stringify=stringify;Buffer.prototype.write=write;}
  }
  if(measure)measured++;
  checks++;bytes+=expected.length;
}
for(const hz of [2,4,5]){
  const calc=w.ApexEvidence.create(),history=w.ApexResearch.create();
  for(let i=0;i<80;i++){
    const {s,packet}=input(-2120+i/hz,{price:100,f:i/7,extra:{champion:'conductor',trades:[]}});
    enrich(s,packet,150,i,hz);
    const shareStockTables=i%5!==0;
    w.niftyBreadth=[packet];w.observerInputs={state:s,shareStockTables};
    const f=calc.next(s,'CE',null,2*i+2,'generated');
    const p={journal:calc.journal(),analysis:history.sample(s,f,packet),candidates:[...f.candidates]};
    const [left,right]=p.candidates.slice(0,2).map(([,r])=>r.rows.find(x=>x.id==='stocks').facts.tables);
    assert.notEqual(left[0],right[0]);
    const count=left.filter(x=>right.includes(x)).length;
    if(shareStockTables){assert.ok(count>0);shared+=count;}
    else assert.equal(count,0);
    check(p,shareStockTables);
    if(i%10===0)check({...p,held:f.current,candidates:[]});
  }
}
if(prior)assert.ok(arms[1].chars<arms[0].chars);
// A shared middle table does not imply equal adjacent tables or a stable
// order. The same input object can change at the next publication.
const a={rows:[['₹" \n \ud800',NaN]]},b={id:2,price:10},c={id:3,price:11};
const left={tables:[a,b,c],record:{side:'CE'}},right={tables:[c,b,a],record:{side:'PE'}};
const reading=facts=>({rows:[{id:'stocks',facts}]});
const p={candidates:[['CE',reading(left)],['PE',reading(right)]],worker:'last'};
for(const tables of [[c,b,{...a}],[b,b,c],[null,b,undefined,Infinity,a],[],null]){
  right.tables=tables;b.price++;
  check(p);
}
const cycle={};cycle.self=cycle;
right.tables=[a,b,cycle];
for(const arm of arms)assert.throws(()=>arm.encode(p),TypeError);
right.tables=[c,b,a];b.price++;
check(p);
const expected=Buffer.from(JSON.stringify(p));
for(const arm of arms){
  const extra={studies:'₹'.repeat(510000),...p};
  assert.ok(arm.bound(extra,arm.encode,[],false,expected.length).equals(expected));
  assert.deepEqual(extra,p);
}
check(p);
console.log(JSON.stringify({checks,bytes,measured,shared,arms}));
