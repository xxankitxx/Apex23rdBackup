'use strict';
// Generated snapshots only. Count schema lookups in private copies of the
// two encoders, checking both against the standard UTF-8 output every time.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),ref=process.argv[2],w={evidenceObserver:true};
for(const name of ['levels','stocks','flows','model','research']){
  const file=path.join(root,'apex/static/insight-'+name+'.js');
  new Function('window',fs.readFileSync(file,'utf8'))(w);
}
function arm(dir){
  const src=fs.readFileSync(path.resolve(dir,'apex/session_evidence.cjs'),'utf8');
  const tag='const cached=names.get(k);',m={exports:{}},count={keys:0};
  assert.equal(src.split(tag).length,2);
  new Function('require','module','count',src.replace(tag,'count.keys++;'+tag))(require,m,count);
  return {count,encode:m.exports.encoder(w.ApexResearch.origin),bound:m.exports.boundedSnapshot};
}
const arms=[ref,root].filter(Boolean).map(arm);
let checks=0,bytes=0,readings=0;
function check(p){
  const expected=Buffer.from(JSON.stringify(p));
  for(const a of arms)assert.ok(expected.equals(a.encode(p)),'snapshot '+checks);
  checks++;bytes+=expected.length;
}
for(const hz of [2,4,5])for(const width of [8,150]){
  const calc=w.ApexEvidence.create(),history=w.ApexResearch.create();
  for(let i=0;i<24;i++){
    const {s,packet}=input(-2120+i/hz,{price:100,f:i/7,extra:{champion:'conductor',trades:[]}});
    enrich(s,packet,width,i,hz);
    w.niftyBreadth=[packet];w.observerInputs={state:s,shareStockTables:true};
    const f=calc.next(s,'CE',null,2*i+2,'generated');
    const p={journal:calc.journal(),analysis:history.sample(s,f,packet),candidates:[...f.candidates]};
    check(p);readings+=p.candidates.length;
    if(i%8===0)check({...p,held:f.current,candidates:[]});
  }
}
const measured=checks,keys=arms.map(a=>a.count.keys);
if(ref)assert.ok(keys[1]<keys[0]);
// Schema order, omissions, collisions with inherited names and the value
// behind a repeated key can all change from one publication to the next.
const proto={inherited:'ignored'},row={id:'flow',note:'₹\n"\ud800'};
const fields=['first','second','rows','constructor','toString','__proto__','\n"₹','x'.repeat(49),
  ...Array.from({length:68},(_,i)=>'extra'+i)];
const p={candidates:[['CE',{}],['PE',{}]],worker:'last'};
for(let i=0;i<80;i++){
  const r=Object.create(proto);
  for(const [j,k] of fields.entries()){
    const value=k==='rows'?[row,null,undefined]:[undefined,null,false,-0,NaN,Infinity,i,'₹\ud800'][(i+j)%8];
    Object.defineProperty(r,k,{value,enumerable:true});
  }
  assert.ok(Object.hasOwn(r,'__proto__'));
  p.candidates[i%2][1]=r;row.value=i;
  check(p);
  fields.push(fields.shift());
}
const last=p.candidates[0][1];
last.cycle=last;
for(const a of arms)assert.throws(()=>a.encode(p),TypeError);
delete last.cycle;
check(p);
const expected=Buffer.from(JSON.stringify(p));
for(const a of arms){
  const large={studies:'₹'.repeat(510000),...p};
  assert.ok(a.bound(large,a.encode,[],false,expected.length).equals(expected));
}
check(p);
console.log(JSON.stringify({checks,bytes,measured,readings,keys}));
