'use strict';
// Synthetic, no feed or paper account. Optionally compare every publication
// against a reference checkout passed as the first argument.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {getHeapStatistics}=require('node:v8');
const root=path.resolve(__dirname,'..');
function load(dir){
  const w={evidenceObserver:true};
  new Function('window',fs.readFileSync(path.join(dir,'apex/static/insight-research.js'),'utf8'))(w);
  return w.ApexResearch;
}
const active=load(root),ref=process.argv[2]?load(process.argv[2]):null;
const start=Date.parse('2027-01-04T10:00:00+05:30')/1000;
function publication(i,t,reset){
  const shift=Math.sin(i/10),bid=24999+shift,ask=25001+shift;
  const s={published_s:t,now:new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' '),
    feed:'LIVE',health:{lag_s:.1},atm:25000,
    reconnects:reset,w0:'2027-01-05',fut_trade_age_s:.1,fut_age:i%19?0.1:4,
    fut_ltp:25000+(i%2?3:-3)+shift,fut_bid:bid,fut_ask:ask,fut_book:{ttq:i%57?1000+20*i+i%7:0}};
  const f={current:{at:t,side:'CE',strike:s.atm,qty:975,essential:true,net:5,coverage:95,score:10,
    rows:[15,20,30,12,15,8].map(budget=>({quality:1,budget,value:10}))}};
  return [s,f];
}
const readers=[active.create(),ref?.create()],bytes=[[],[]];
const heap=()=>getHeapStatistics().used_heap_size;
const median=a=>a.sort((x,y)=>x-y)[a.length>>1];
const overhead=median(Array.from({length:101},()=>{const h=heap();return heap()-h;}));
let i=0,t=start,reset=0;
for(const [length,hz] of [[1200,1],[540,8],[40,1]]){
  // Reset into a short window after a long one. The burst crosses the
  // buffer threshold and should still use every eligible pair.
  reset++;
  const history=[];
  for(let j=0;j<length;j++,i++){
    t+=1/hz;
    const [s,f]=publication(i,t,reset),out=[],used=[];
    history.push({t,px:s.fut_ltp,vol:s.fut_book.ttq,bid:s.fut_bid,ask:s.fut_ask,quoteAt:t-s.fut_age});
    for(const k of i%2?[1,0]:[0,1]){
      if(!readers[k])continue;
      const h=heap();
      out[k]=readers[k].sample(s,f);
      used[k]=heap()-h-overhead;
    }
    assert.deepStrictEqual(out[0].micro,active.micro({t},history));
    if(j===0)assert.equal(out[0].micro.n,0);
    if(hz===8&&j===539)assert.ok(out[0].micro.n>512);
    if(ref){
      assert.deepStrictEqual(out[0],out[1]);
      assert.equal(JSON.stringify(out[0]),JSON.stringify(out[1]));
      if(hz===1&&j>=900&&used.every(n=>n>0))for(const k of [0,1])bytes[k].push(used[k]);
    }
  }
}
// Positive heap deltas are diagnostic only, not retained RAM or a GC count.
console.log(JSON.stringify({samples:i,windows:reset,reference:!!ref,warmPairs:bytes[0].length,
  medianHeapDelta:ref?{before:median(bytes[1]),after:median(bytes[0])}:undefined}));
