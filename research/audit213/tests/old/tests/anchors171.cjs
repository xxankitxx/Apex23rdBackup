'use strict';
// Constructed, in-memory frames only. Do not read any stored market sample.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const w={};
for(const name of ['stocks','levels']){
  const code=fs.readFileSync(path.join(__dirname,'../apex/static/insight-'+name+'.js'),'utf8');
  new Function('window',code)(w);
}
const day='2026-12-22',expiry='2026-12-29',start=100000;
const state=t=>({now:day+' 10:01:00',feed:'LIVE',mode:'live',published_s:t,reconnects:1,w0:expiry,
  blackout:{on:false,gaps_today:0},eq:[],atm:25000});
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-8,a+' differs from '+b);
const stocks=(i,px,side='CE',age=.1,stream='cash')=>{
  const t=start+i;
  w.niftyBreadth=[{day,made:t,stream,status:'Streaming',asof:'2026-11-25',verified:'2026-12-21',resolved:50,
    stocks:Array.from({length:50},(_,j)=>['S'+j,2,'grp',t-age,px])}];
  return w.ApexStocks(state(t),side);
};
let passed=0;
function check(name,fn){
  w.ApexStocks.reset();w.ApexLevels.reset();w.niftyBreadth=[];
  try{fn(); console.log('ok',name);passed++;}
  catch(e){console.error(name,e.message);process.exitCode=1;}
}
check('causal subsecond endpoints for all 50 across three intervals',()=>{
  for(const [i,p] of [[0,100],[600,101],[840,102]]){
    stocks(i+.1,p);
    stocks(i+.8,500); // Visible only after each requested endpoint.
  }
  const a=stocks(900.3,103),b=stocks(900.3,103,'PE');
  assert.equal(a.scope,'50/50 scored');
  near(a.value,100);near(b.value,-100);near(a.quality,1);near(b.quality,1);
  assert.equal(a.attribution.filter(x=>x.windows===3).length,50);
  near(a.attribution.reduce((n,x)=>n+x.net,0),20);
});
check('eligibility still uses exchange time, vintage and latest causal generation',()=>{
  stocks(.1,99,'CE',9.99);
  stocks(.9,100);
  assert.equal(stocks(60.2,101).value,null);
  w.ApexStocks.reset();
  stocks(.1,99);stocks(.4,102,'CE',.1,'new');
  assert.equal(stocks(60.5,101).value,null);
});
const keys=['25000|CE','24950|CE','24900|CE','25050|CE','25000|PE','25050|PE','25100|PE','24950|PE'];
const packet=(t,stream='cash')=>{
  const marks={FUT:[25015,t]}, options={}, rows={};
  for(const k of keys){
    marks[k]=[k.endsWith('CE')?105:95,t];options[k]=[100,101,102];
    rows[k]={minutes:45,pivots:[{kind:'high',t:'09:48',known:'09:51',line:103}]};
  }
  return {day,made:t,stream,anchors:{day,expiry,generation:1,previous:'2026-12-21',second:'2026-12-18',
    made:t,marks,options,swings:{through:'10:01',rows},future:{today:25010,previous:25000,second:24980,expiry,
      pivots:[{kind:'low',start:'09:46',known:'09:49',line:24990}]}}};
};
check('current off-band marks cannot suppress viable backup charts',()=>{
  const s={...state(start),fut_age:.1,fut_trade_age_s:.1};
  const primary=packet(start),backup=packet(start-1,'backup');
  primary.anchors.marks={'25500|PE':[30,start],'25000|CE':[44,start-6]};
  w.niftyBreadth=[primary,backup];
  const a=w.ApexLevels(s,'CE',{}).anchor;
  assert.match(a.scope,/8\/8/);near(a.quality,11/15);near(a.value,100);
  const b=w.ApexLevels(s,'PE',{}).anchor;
  near(b.value,-100);near(b.quality,11/15);
  assert.equal(w.ApexLevels.source(s).a,backup.anchors);
  backup.anchors.generation=0;
  assert.equal(w.ApexLevels(s,'CE',{}).anchor.value,null);
  backup.anchors.generation=1;
  backup.anchors.made-=3;
  assert.equal(w.ApexLevels(s,'CE',{}).anchor.value,null);
});
check('first fractional second accepts only prints at or after the open',()=>{
  const s={...state(start+.7),now:day+' 09:15:00'};
  const b=packet(start);
  b.anchors.marks[keys[0]][1]=start-.1;
  w.niftyBreadth=[b];
  const r=w.ApexLevels(s,'CE',{});
  assert.match(r.structure.scope,/7\/8 fresh/);near(r.anchor.quality,3.5/15);
});
check('retests require departure, return and escape independent of AVWAP',()=>{
  let r;
  for(const [i,p] of [100,102,100,102].entries()){
    const b=packet(start+i);
    b.anchors.options={};
    b.anchors.marks=Object.fromEntries(keys.map(k=>[k,[p,start+i]]));
    w.niftyBreadth=[b];
    const s={...state(start+i),now:day+' 10:01:0'+i};
    r=w.ApexLevels(s,'CE',{});
    assert.equal(r.anchor.value,null);
    if(i<3)assert.equal(r.structure.value,null);
  }
  assert.match(r.structure.scope,/8 tested/);
  near(r.structure.quality,.1);near(r.structure.value,0);
});
check('futures-only backup, ahead and stale cuts',()=>{
  const s={...state(start),fut_age:.1,fut_trade_age_s:.1,fut_trade_stamp_s:start};
  const a=packet(start),b=packet(start-1,'backup');
  a.anchors.marks={};b.anchors.marks={FUT:[25015,start-1]};
  w.niftyBreadth=[a,b];
  const read=()=>w.ApexLevels(s,'CE',{}).anchor;
  near(read().quality,3/15);
  for(const t of [start,start+1,start-5.01]){
    b.anchors.marks.FUT[1]=t;
    assert.equal(read().value,null);
  }
  b.anchors.marks.FUT[1]=start-1;
  s.fut_trade_stamp_s=start+.001;
  assert.equal(read().value,null);
  s.fut_trade_stamp_s=start;
  b.made=start+.01;
  assert.equal(read().value,null);
});
check('first second excludes a pre-open futures report from support and resistance',()=>{
  const s={...state(start+.7),now:day+' 09:15:00',fut_ltp:25100,fut_age:1.7,
    fut_trade_age_s:1.7,fut_trade_stamp_s:start-1};
  assert.match(w.ApexLevels(s,'CE',{}).structure.scope,/No fut/);
});
check('invalid primary IDs cannot supply standalone or dated fallback prices',()=>{
  const eq=(id,ltp)=>({id,sym:'S0',wn:2,wtag:'exact',ltp,age_s:.5});
  for(const id of [true,-1,'0',.5,0])for(const dated of [false,true]){
    w.ApexStocks.reset();
    w.niftyBreadth=dated ? [{day,made:start,stream:'cash',status:'Connecting',
      asof:'2026-11-25',verified:'2026-12-21',resolved:50,
      stocks:Array.from({length:50},(_,j)=>['S'+j,2,'group',null,null])}] : [];
    w.ApexStocks({...state(start),eq:[eq(id,100)]},'CE');
    w.niftyBreadth=[];
    const v=w.ApexStocks({...state(start+60),eq:[eq(id,101)]},'CE').value;
    assert.equal(v,id===0?100:null);
  }
});
console.log(passed,'generated checks passed');
