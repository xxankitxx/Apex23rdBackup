'use strict';
// Generated eight-contract snapshots and delayed stage receipts. Optional
// argument selects an independent reference worker for byte comparisons.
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
const encode=current.encoder(w.ApexResearch.origin),old=prior?.encoder(w.ApexResearch.origin);
let comparisons=0,bytes=0;
function check(pack){
  const expected=Buffer.from(JSON.stringify(pack));
  assert.ok(encode(pack).equals(expected),'snapshot '+comparisons);
  if(old)assert.ok(old(pack).equals(expected));
  comparisons++;bytes+=expected.length;
}
for(let i=0;i<48;i++){
  const {s,packet}=input(-2120+i,{price:100,f:i/7,extra:{champion:'conductor',trades:[]}});
  enrich(s,packet,8,i,1);
  w.niftyBreadth=[packet];w.observerInputs={state:s};
  const f=calc.next(s,'CE',null,i*2+2,'generated');
  assert.equal(f.candidates.size,8);
  const pack={journal:calc.journal(),analysis:history.sample(s,f,packet),candidates:[...f.candidates]};
  check(pack);
  check({...pack,held:f.current,candidates:[]});
}
// Exercise the boundary on each side, a buffer growth, then reuse.
for(const size of [509,510,511,1000,400000,1]){
  const table='₹'.repeat(size);
  check({prefix:'🎈 \uD800 \\ "',table,other:[table,null,Infinity,undefined],end:5});
}
function receipts(mod){
  let reads=0;
  const state={ApexResearch:{},ApexEvidence:{
    CALL:{version:1,old:{sidewatch:5,lab:15}},turned:()=>true,
    callTotal(s){
      const ready=s.published_s>=101;
      return {n:ready?3:1,of:3,total:12.5,bucket:'split',rows:[
        {id:'evidence',x:1,weight:1},{id:'lab',x:ready?0:null,weight:1},
        {id:'premium',x:ready?-1:null,weight:1},{id:'sidewatch',x:ready?1:null,weight:0}]};
    }
  }};
  const recorder=mod.recorder(state),out=[];
  const p={key:'generated',t_in:100,trigger_t:99,rr:'CE',strike:25000};
  for(let t=100;t<104;t++){
    const s={published_s:t,pos:t===103?null:p,trades:t===103?[{...p,t_out:102.5}]:[]};
    const a={at:t,side:p.rr,strike:p.strike,get rows(){reads++;return [];}};
    const f={current:a},x={lab:{t:t-.2,path:[]},hold:{events:[]}};
    recorder.note(s,f,x,t,t);
    out.push(recorder.row(s,f,{},null,t));
    // Delay a successful append for one tick. No late receipt may be lost.
    if(t!==101)recorder.written();
  }
  assert.deepEqual(out[1].vectors.map(v=>[v.reading,v.v]),[['lab',0],['premium',-1]]);
  assert.deepEqual(out[2].vectors,out[1].vectors);
  assert.deepEqual(out[3].vectors.map(v=>v.stage),['sale']);
  return {reads,bytes:JSON.stringify(out)};
}
const result=receipts(current);
assert.equal(result.reads,2); // Only the fill and sale require the original six scores.
if(prior)assert.equal(result.bytes,receipts(prior).bytes);
console.log(JSON.stringify({comparisons,bytes,receipts:4,fullVectors:result.reads}));
