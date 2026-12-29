'use strict';
// Generated snapshots only. Optional argument is the Doc 240 source directory.
const assert=require('node:assert/strict'),path=require('node:path');
const current=require('../apex/session_evidence.cjs');
const reference=process.argv[2]?require(path.resolve(process.argv[2],'apex/session_evidence.cjs')):null;
const originals=new WeakMap(),origin=p=>originals.get(p);
const encode=current.encoder(origin),before=reference?.encoder(origin);
const fact=k=>({key:k,record:{at:0},text:'₹ "出" \ud800 \u0001',missing:undefined});
const rows=['anchor','stocks','flow','oi','structure','sellers'].map(id=>({
  id,value:0,reason:'Testing '+id,quality:.75,points:0,facts:fact(id),scope:'all',missing:undefined
}));
const held={strike:25000,side:'CE',rows};
const books=Array.from({length:8},(_,i)=>({k:'k'+i,bid:99,ask:100,orders:10,skew:0,pulses:[],
  pulse:null,strongest:null,budget:{volume:55,attributed:0},shared:[],validUntil:42}));
const queue={events:[],strongest:null,strongestAny:null,exit:{top:null},tracked:true};
const analysis={queue,oiFacts:rows[3].facts,sellerFacts:rows[5].facts,books};
const pack={at:0,analysis,held,candidates:[],worker:'generated'};
// Count calls only during synchronous encoding. Avoid a host-speed threshold.
function calls(fn){
  const js=JSON.stringify,write=Buffer.prototype.write;
  const count={stringifies:0,writes:0};
  try{
    JSON.stringify=function(...args){count.stringifies++;return js(...args);};
    Buffer.prototype.write=function(...args){count.writes++;return write.apply(this,args);};
    fn(pack);
  }finally{JSON.stringify=js;Buffer.prototype.write=write;}
  return count;
}
const source=books.map((b,i)=>Array.from({length:7},(_,j)=>Object.freeze({k:b.k,at:i,side:j%2,mark:100+j})));
for(let i=0;i<150;i++){
  pack.at=i;
  pack.held=i%6===5?null:held;
  pack.candidates=pack.held?[]:[['CE',held],['PE',{...held,side:'PE'}]];
  for(const row of rows){
    row.facts.record.at=i;
    row.value=[NaN,Infinity,-0,1e-7,-1.25,42][i%6];
  }
  // Sometimes the apparently shared facts are separate objects with different values.
  analysis.sellerFacts=i%9===0?{...rows[5].facts,record:{at:i-1}}:rows[5].facts;
  for(const [j,b] of books.entries()){
    b.bid=i+j;
    const active=i%5===1||i%5===2&&j===7;
    b.pulses=active?source[j].map(e=>{
      const p={...e,response:i/4,age:i-e.at,state:i%2?'resting':'gone',now:i%2?500:0};
      originals.set(p,e);return p;
    }):[];
    b.pulse=b.pulses[1]??null;
    b.strongest=b.pulses.at(-1)??null;
  }
  queue.events=books[0].pulses.slice();
  queue.strongest=books[0].strongest;
  queue.strongestAny=books.at(-1).strongest;
  if(i%5===3)queue.strongestAny={age:i,reason:'without a ladder'};
  if(i%5===4)books[3].pulse={age:i,reason:'single event'};
  const expected=Buffer.from(JSON.stringify(pack));
  assert.ok(encode(pack).equals(expected),'new snapshot '+i);
  if(before)assert.ok(before(pack).equals(expected),'reference snapshot '+i);
  if(i===10&&before){
    const prev=calls(before),next=calls(encode);
    assert.ok(next.stringifies<prev.stringifies&&next.writes<prev.writes);
    console.log('Quiet held frame',prev,'→',next);
  }
}
console.log('PASS 150 generated held/flat snapshots including quiet, mixed and active ladders');
