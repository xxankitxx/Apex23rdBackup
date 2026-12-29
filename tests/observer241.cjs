'use strict';
// Generated observations only. Optional path to the starting build's apex/static.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const date='2026-12-30', w0='2027-01-05', T=Date.parse(date+'T10:00:00+05:30')/1000;
function load(dir){
  const w={ApexSwitches:{LEVEL_HISTORY_REPAIR:true,REPEATED_OI_POLL_REPAIR:true},reads:0,removals:0};
  class CountMap extends Map{
    get(k){if(Number.isInteger(k)&&k>=23000&&k<=27000)w.reads++;return super.get(k);}
    delete(k){if(typeof k==='string'&&k.startsWith('cross:'))w.removals++;return super.delete(k);}
  }
  for(const file of ['levels','flows']){
    const js=fs.readFileSync(path.join(dir,'insight-'+file+'.js'),'utf8');
    new Function('window','Map',js)(w,CountMap);
  }
  return w;
}
const mod=load(path.resolve(__dirname,'../apex/static')),ref=process.argv[2]&&load(path.resolve(process.argv[2]));
const state=t=>({mode:'live',feed:'LIVE',now:date+' 10:00:00',published_s:T+t,
  w0,reconnects:0,health:{lag_s:0},blackout:{on:false,gaps_today:0},atm:25000});
let charts=0, comparisons=0;
function chart(id,t,px,lag=0,link=0){
  const args=[{...state(t),reconnects:link},id,T+t-lag,px];
  const out=mod.ApexLevels.cross(...args);
  if(ref)assert.deepEqual(out,ref.ApexLevels.cross(...args));
  charts++;
  return out;
}
function signal(method){
  mod.ApexLevels[method]();
  if(ref)ref.ApexLevels[method]();
}
for(let i=0;i<=3;i++)chart('exact',i,[25000,25030,25000,25030][i]);
assert.equal(chart('exact',2702,25030).support.count,1);
assert.equal(chart('exact',2703,25030).support,null);
signal('reset');
// Repeated points, distance ties, new swings, late stamps, gaps, hard rewinds,
// one interruption, a stream change and the cross-market retention limit.
for(let i=0;i<185;i++){
  if(i===90)signal('interrupt');
  const t=i+(i>=35?9:0)-(i>=160?3:0);
  for(let j=0;j<50;j++){
    const px=(1000+j*21)+(i%30===0?0:Math.round(12*Math.sin((i%90)/7+j))*.5);
    chart('cash:'+j,t,px,i===100?2:0,+(i>=135));
  }
}
assert.equal(mod.removals,0);
for(let j=0;j<130;j++)chart('extra:'+j,250,1000+j);
assert.equal(mod.removals,52);
assert.equal(chart('cash:0',251,1000,6),null);
function sample(i,age,options={}){
  const t=i*90+age, stamp=T+i*90, k=25000;
  const chain=Array.from({length:25},(_,n)=>[k+50*(n-12),100000+i*(n-14)*75,80000-i*(n-8)*60]);
  const heroes=[-100,-50,0,50,100].flatMap(d=>['CE','PE'].map(rr=>{
    const strike=k+d,bid=120+i*(rr==='CE'?1:-1);
    return {strike,rr,id:2*strike+Number(rr==='CE'),ttq:1e4+t,age_s:.1,depth_age_s:.1,
      bid,ask:bid+.1,depth_bid:bid,depth_bqty:130,bqty:130,aqty:130,vega:2,iv:17+i*.1};
  }));
  return {...state(t),chain_stamp_s:stamp,chain_expiry:w0,pressure:{chain_age:age,pair_skew_s:0},
    spot:k,chain,heroes,fut_age:.1,fut_bid:k,fut_ask:k+.1,greek_age_s:.1,...options};
}
function read(s,rr='CE'){
  const got=mod.ApexFlows(s,rr,{qty:130}).position;
  if(ref){
    const expected=ref.ApexFlows(s,rr,{qty:130}).position;
    assert.deepEqual(got,expected);
    assert.equal(JSON.stringify(got),JSON.stringify(expected));
  }
  comparisons++;
  return got;
}
let full;
for(let i=0;i<=42;i++){
  full=read(sample(i,0));
  read(sample(i,1,{spot:25050}),'PE');
  read(sample(i,2,{pos:{strike:25000,rr:'CE',qty:130,key:'NIFTY|OPT|'+w0+'|25000|CE'}}));
}
const windows=full.items.find(x=>x.startsWith('Other windows'));
for(const minutes of [3,5,15,30,60])assert.ok(windows.includes(minutes+'m '),windows);
mod.reads=0;
if(ref)ref.reads=0;
for(let age=3;age<=15;age++){
  const x=read(sample(42,age,{spot:25100}),age%2?'CE':'PE');
  assert.equal(x.facts.record.oi_age_s,age);
  assert.ok(x.items.includes(windows));
}
assert.equal(mod.reads,0);
const oldReads=ref?.reads;
const changed=read(sample(43,0,{spot:24900}));
assert.ok(mod.reads>0);
assert.ok(changed.items[0].includes('24900'));
const echo=read(sample(44,0,{chain:sample(43,0).chain}));
assert.equal(echo.facts.record.oi_age_s,90);
read(sample(45,0,{chain:[]}));
read(sample(46,0));
read(sample(47,0,{chain:sample(47,0).chain.filter(([k])=>k!==25000)}));
read(sample(47,1));
read(sample(0,0));
console.log('PASS',charts,'cross readings,',comparisons,'OI comparisons;',
  'same receipt strike reads across 13 publications',ref?oldReads+' -> 0':'0',ref?'· identical to reference':'');
