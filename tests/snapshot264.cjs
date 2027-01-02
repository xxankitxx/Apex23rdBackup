'use strict';
// Generated chart updates only. Optional argument is the frozen worker tree.
const assert=require('node:assert/strict'),path=require('node:path');
const {encoder,boundedSnapshot}=require('../apex/session_evidence.cjs');
const cur=encoder(),old=process.argv[2]?require(path.resolve(process.argv[2],'apex/session_evidence.cjs')).encoder():null;
const word='₹ "quote" \ud800 \n \\ 🙂';
const point=i=>[i*5,Math.sin(i),Math.cos(i),null,word+i,i/7,i,0,1,2,null,25100,25150];
const series=[],pack={head:word,analysis:{series},worker:'last'};
let checks=0;
function check(){
  const bytes=Buffer.from(JSON.stringify(pack));
  assert.ok(cur(pack).equals(bytes),'updated '+checks);
  if(old)assert.ok(old(pack).equals(bytes),'reference '+checks);
  checks++;
}
for(let i=0;i<365;i++){
  series.push(point(i));check();
  series.at(-1)[3]=i+.125;check();
}
series.splice(0,4);check();
for(let i=365;i<750;i++){
  series.shift();series.push(point(i));check();
  if(i%79===0){series[10]=point(-i);check();}
}
series.shift();check();
series.splice(0,3);series.push(null,undefined,NaN,point(751));check();
series.unshift({large:word.repeat(30000)});check();
series.shift();check();
const cycle={};cycle.bad=cycle;
series.shift();series.push(cycle,point(752));
assert.throws(()=>cur(pack),TypeError);
series.splice(-2,1,point(753));check();
const bytes=Buffer.from(JSON.stringify(pack));
assert.ok(boundedSnapshot({studies:word.repeat(80000),...pack},cur,[],false,bytes.length).equals(bytes));
check();
series.length=0;check();
for(let i=0;i<361;i++)series.push(point(i));
check();
const arms=[old,cur],timings=[[],[]],writes=[0,0];
for(let i=0;i<1020;i++){
  series.shift();series.push(point(2000+i));
  const results=[];
  for(const j of i%2?[1,0]:[0,1]){
    if(!arms[j])continue;
    const write=Buffer.prototype.write;
    if(i===0)Buffer.prototype.write=function(s,...args){writes[j]+=s.length;return write.call(this,s,...args);};
    try{
      const start=performance.now();
      results[j]=arms[j](pack);
      if(i>=20)timings[j].push((performance.now()-start)*1000);
    }finally{if(i===0)Buffer.prototype.write=write;}
  }
  assert.ok(results[1].equals(old?results[0]:Buffer.from(JSON.stringify(pack))));
}
console.log(JSON.stringify({checks,rolling:1020,writeChars:writes,rollingUs:timings.map(t=>{
  t.sort((a,b)=>a-b);return t.length?[t[500],t[950],t[990],t.at(-1)]:null;
})}));
