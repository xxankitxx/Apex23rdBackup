'use strict';
// Generated, no trading data. Both speed paths must be byte-identical even
// with mutable snapshots, a different anchor, missing fields or escaped text.
const path=require('node:path'),assert=require('node:assert/strict');
const origins=new WeakMap(),origin=p=>origins.get(p);
const current=require('../apex/session_evidence.cjs').encoder(origin);
const reference=process.argv[2]?require(path.resolve(process.argv[2],'apex/session_evidence.cjs')).encoder(origin):null;
const source=Array.from({length:20},(_,i)=>Object.freeze({k:i,at:56,size:25+i,mark:100,name:'₹ "ȁ"'}));
const extras=[0,-0,.1,1e-7,4e24,Number.MAX_VALUE,Infinity,NaN,undefined,null];
const count=[0,0].map(()=>({writes:0,stringify:0}));
let checks=0;
function check(encode,k,pack,expected){
  if(!encode)return;
  let data;
  const js=JSON.stringify,wr=Buffer.prototype.write;
  try{
    JSON.stringify=function(...args){count[k].stringify++;return js(...args);};
    Buffer.prototype.write=function(...args){count[k].writes++;return wr.apply(this,args);};
    data=encode(pack);
  }finally{JSON.stringify=js;Buffer.prototype.write=wr;}
  assert.equal(data.toString(),expected);checks++;
}
const anchor={id:'anchor',value:0},stock={id:'stocks',value:-7};
const tail=['position','structure','sellers'].map(id=>({id,text:'\\\ud800'}));
for(let i=0;i<180;i++){
  anchor.value=i;
  const pulses=source.map((e,k)=>{
    const state=['gone','out of view','resting','traded through','₹\\\n"\ud800','',undefined][(i+k)%7];
    const p={...e,response:extras[i%10],age:extras[k%10],state,now:extras[(i+k)%10]};
    if(k!==9)origins.set(p,e);
    return p;
  });
  const candidates=Array.from({length:16},(_,j)=>{
    const a=j===3?{...anchor,value:-2}:anchor;
    const b=j===5?{...stock,value:5}:stock;
    const t=j===1?tail.map(x=>({...x,suffix:j})):tail;
    const rows=[a,b,{id:'flow',j,large:j===6&&i===38?'₹'.repeat(380000):'x'},...t];
    if(j===12&&i%2)rows[0]=null;
    if(j===13&&i%3)rows[1]=undefined;
    if(j===14&&i%4)rows[3]={...tail[0],sign:-i};
    if(j===15&&i%5)rows.reverse();
    return [j,{rows}];
  });
  const pack={i,analysis:{books:[{pulses,pulse:pulses[0]}],queue:{events:pulses,strongest:pulses[i%20]}},candidates};
  const expected=JSON.stringify(pack);
  check(reference,0,pack,expected);check(current,1,pack,expected);
}
if(reference){
  assert.ok(count[1].writes<count[0].writes);
  assert.ok(count[1].stringify<count[0].stringify);
}
console.log({checks,count});
