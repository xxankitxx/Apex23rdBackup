'use strict';
// Generated snapshots, no worker or market files. An optional Doc 268
// control sees exactly the same objects, including deliberate mutations.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),ref=process.argv[2],w={evidenceObserver:true};
for(const name of ['levels','stocks','flows','model','research']){
  const file=path.join(root,'apex/static/insight-'+name+'.js');
  new Function('window',fs.readFileSync(file,'utf8'))(w);
}
const arms=[ref,root].filter(Boolean).map(folder=>{
  const m=require(path.resolve(folder,'apex/session_evidence.cjs'));
  return {encode:m.encoder(w.ApexResearch.origin),bound:m.boundedSnapshot,calls:0,chars:0};
});
let checks=0,bytes=0;
function check(p,measure=false){
  const raw=JSON.stringify,expected=Buffer.from(raw(p));
  for(const arm of arms){
    let out;
    try{
      if(measure)JSON.stringify=function(v,...args){
        const s=raw(v,...args);
        if(v?.id==='flow'){arm.calls++;arm.chars+=s.length;}
        return s;
      };
      out=arm.encode(p);
    }finally{JSON.stringify=raw;}
    assert.ok(out.equals(expected),'snapshot '+checks);
  }
  checks++;bytes+=expected.length;
}
let example;
const work=[];
for(const rich of [false,true])for(const width of [8,150]){
  const calc=w.ApexEvidence.create(),history=w.ApexResearch.create();
  for(const a of arms)a.chars=a.calls=0;
  for(let i=0;i<32;i++){
    const {s,packet}=input(-2120+i/5,{f:0,extra:{champion:'conductor',trades:[]}});
    if(rich)enrich(s,packet,width,i,5);
    else for(let j=1;j<width;j++)s.heroes.push({
      strike:25000+Math.floor(j/2)*50,rr:j%2?'PE':'CE',id:j+2,bid:100,ask:100.25,
      ltp:100,age_s:.1,aqty:4000,bqty:4000,depth_age_s:.1,depth_bid:100,depth_bqty:4000});
    w.niftyBreadth=[packet];w.observerInputs={state:s,shareStockTables:true};
    const f=calc.next(s,'CE',null,2*i+2,'generated');
    const p={journal:calc.journal(),analysis:history.sample(s,f,packet),candidates:[...f.candidates]};
    check(p,true);
    example??=p.candidates[2][1].rows[2];
    if(i%7===0)check({...p,candidates:[],held:f.current});
  }
  const calls=arms.map(a=>a.calls),chars=arms.map(a=>a.chars);
  if(ref&&!rich)assert.ok(calls[1]<calls[0]&&chars[1]<chars[0]);
  work.push({rich,width,calls,chars});
}
const row={...example,items:['₹\n"\\\ud800']};
assert.equal(row.id,'flow');assert.equal(row.value,null);
const pack=r=>({candidates:[['CE',{rows:[r]}]],worker:'last'});
const p=pack(row);
for(let i=0;i<48;i++){
  row.items[0]=i%2?'new':'old';
  row.overlap=[0,-0,NaN,Infinity,null,undefined,1][i%7];
  row.detail='changed '+i;
  check(p);check(p);
}
for(const k of Object.keys(row)){
  const original=row[k];
  row[k]=k==='items'?['a replacement']:k==='id'?'anchor':'replacement';
  check(p);
  row[k]=original;
  check(p);
  const reverse=Object.fromEntries(Object.entries(row).reverse());
  check(pack(reverse));
  delete reverse[k];check(pack(reverse));
}
const many={candidates:Array.from({length:24},(_,i)=>[String(i),{rows:[{...row,detail:String(i)}]}])};
check(many);check(many);
many.candidates.reverse();
check(many);check(p);
for(const items of [[],['a','b'],[1,null],new Array(3),['₹'.repeat(2049)],Array(9).fill('x'),null]){
  row.items=items;check(p);check(p);
}
row.items=['original'];check(p);
for(const bad of [1n,row]){
  row.overlap=bad;
  for(const arm of arms)assert.throws(()=>arm.encode(p),TypeError);
  row.overlap=0;check(p);
}
// Failed and oversized writes cannot corrupt the next matching row.
for(const arm of arms){
  const expected=Buffer.from(JSON.stringify(p)),large={studies:'₹'.repeat(510000),...p};
  assert.ok(arm.bound(large,arm.encode,[],false,expected.length).equals(expected));
}
check(p);
console.log(JSON.stringify({checks,bytes,work}));
