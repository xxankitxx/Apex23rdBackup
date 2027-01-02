'use strict';
// Generated snapshots only. An optional reference tree measures warm
// serialization with the same growing chart and journal on both arms.
const assert=require('node:assert/strict'),path=require('node:path');
const {encoder,boundedSnapshot}=require('../apex/session_evidence.cjs');
const quick=encoder(),old=process.argv[2]?require(path.resolve(process.argv[2],'apex/session_evidence.cjs')).encoder():null;
const entries=[],stages=[],series=[];
const words='₹ "quoted" \\ \n \ud800';
const row=i=>({i,clock:'10:00:01',words,why:Array.from({length:6},(_,k)=>words.repeat(4)+k),
  net:i/3,other:[undefined,-0,NaN,Infinity,1e-7,Number.MAX_VALUE]});
const point=i=>[i,.1*i,null,i%4,words,null,null,i/3,5,6,7,8,9,10,11];
function add(i){
  const key=words+i;
  entries.push([key,row(i)]);
  stages.push([key,{fill:row(i),verified:row(i+1),decision:row(i+2),close:row(i+3)}]);
}
function pack(i){
  return {version:1,journal:{scope:words,entries:[...entries],stages:[...stages]},
    analysis:{series,counts:{n:i}},health:{sequence:2*i},worker:'last'};
}
let checks=0;
const check=p=>{
  const expected=Buffer.from(JSON.stringify(p));
  assert.ok(quick(p).equals(expected),'snapshot '+checks);
  if(old)assert.ok(old(p).equals(expected));
  checks++;
};
for(let i=0;i<32;i++){
  add(i);
  for(let j=0;j<11;j++)series.push(point(i*11+j));
  check(pack(i));check(pack(i));
}
for(let i=0;i<9;i++)series.push(point(i));
const st=stages[7][1];
for(const change of [
  ()=>{series.at(-1)[1]=-1;},
  ()=>{series[9]=point(991);},
  ()=>{series.shift();series.push(point(998));},
  ()=>{entries[0][1]=row(700);},
  ()=>{entries[3][0]+='x';},
  ()=>{st.decision={...st.decision,superseded:true};},
  ()=>{delete st.fill;},
  ()=>{st.fill=row(20);},
  ()=>{const v=st.verified;delete st.verified;st.verified=v;},
  ()=>{st.extra={mutable:1};},
  ()=>{st.extra.mutable++;},
  ()=>{delete st.extra;},
  ()=>{stages.reverse();},
  ()=>{entries.shift();stages.shift();add(35);}
]){
  change();check(pack(checks));check(pack(checks));
}
// A failed encoding or an in-place omission must not poison saved ranges.
const cycle={};cycle.loop=cycle;
assert.throws(()=>quick({...pack(7),cycle}),TypeError);
const p=pack(8),expected=Buffer.from(JSON.stringify(p));
const oversized={studies:words.repeat(90000),...p};
assert.ok(boundedSnapshot(oversized,quick,[],false,expected.length).equals(expected));
check(pack(9));
// A range too large to retain, an empty new session, and a different
// journal with the same count must not reuse a previous byte range.
const large=pack(10);
large.journal.entries[0]=['oversize',{notes:'x'.repeat(262144)}];
check(large);check(large);
check({journal:{entries:[],stages:[]},analysis:{series:[]}});
check(pack(11));check(pack(12));
const metrics=[];
for(const encode of [old,quick]){
  if(!encode)continue;
  const copy=Buffer.prototype.copy,write=Buffer.prototype.write;
  const info={copies:0,writes:0};
  try{
    Buffer.prototype.copy=function(...a){info.copies++;return copy.apply(this,a);};
    Buffer.prototype.write=function(...a){info.writes++;return write.apply(this,a);};
    assert.ok(encode(p).equals(expected));
  }finally{Buffer.prototype.copy=copy;Buffer.prototype.write=write;}
  metrics.push(info);
}
if(old){
  assert.ok(metrics[1].copies<metrics[0].copies);
  assert.ok(metrics[1].writes<metrics[0].writes);
}
const timings=[[],[]],arms=[old,quick];
for(let i=0;i<320;i++){
  series.at(-1)[1]=i+.1234;
  const a=pack(i),results=[];
  for(const j of i%2?[0,1]:[1,0]){
    if(!arms[j])continue;
    const begin=performance.now();
    results[j]=arms[j](a);
    const us=(performance.now()-begin)*1000;
    if(i>=20)timings[j].push(us);
  }
  assert.ok(results[1].equals(old?results[0]:Buffer.from(JSON.stringify(a))));
}
console.log(JSON.stringify({checks,comparisons:320,bytes:expected.length,metrics,
  warmUs:timings.filter(t=>t.length).map(t=>{
    t.sort((a,b)=>a-b);
    return {n:t.length,p50:t[149],p95:t[284],max:t.at(-1)};
  })}));
