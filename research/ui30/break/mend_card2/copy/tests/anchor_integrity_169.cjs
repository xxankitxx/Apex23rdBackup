'use strict';
// Generated, one-frame observations and small endpoint sets. No feeds, timers or stored states.
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const w={};
for(const n of ['levels','stocks']){
  const p=path.join(__dirname,'../apex/static/insight-'+n+'.js');
  vm.runInNewContext(fs.readFileSync(p,'utf8'),{window:w});
}
const day='2026-12-22', start=100000;
const expiry='2026-12-29';
const state=(i,rows=[])=>({published_s:start+i,now:day+' 10:01:00',w0:expiry,mode:'live',feed:'LIVE',
  atm:25000,reconnects:2,blackout:{on:false,gaps_today:1},fut_age:.2,fut_trade_age_s:.2,eq:rows});
const eq=(ltp,id=1,age_s=.1)=>({sym:'S0',wn:2,id,age_s,ltp,wtag:'exact',group:'banks'});
const envelope=(i,stream='s')=>({day,made:start+i,asof:'2026-11-25',verified:'2026-12-21',status:'Streaming',
  stream,resolved:50,stocks:Array.from({length:50},(_,j)=>['S'+j,2,'group'+j%2,start+i-.1,100+i/500])});
const backup=(i)=>({day,made:start+i,stream:'backup',stocks:[],anchors:{day,made:start+i,expiry,
  generation:2,previous:'2026-12-21',second:'2026-12-18',marks:{'25000|CE':[101,start+i-.2]},
  future:{expiry},options:{'25000|CE':[99,98,97]},swings:{through:'10:01',rows:{'25000|CE':{minutes:30,pivots:[
    {kind:'low',t:'09:50',known:'09:53',line:96}]}}},context:{oiClock:'field'}}});
const show=(i,side='CE',rows=[],reports=[])=>{
  w.niftyBreadth=reports;
  return w.ApexStocks(state(i,rows),side);
};
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-9,a+' vs '+b);
const s=state(60), a=backup(60), b=envelope(59);
w.niftyBreadth=[a,b];
const source=()=>w.ApexLevels.source(s);
const watch={ok:true,day,expiry,made:start+60,t:'10:01',call:{strike:25000},
  samples:{t:'10:01',CE:{side:'CE',strike:25000,pivots:[{kind:'low',t:'09:50',known:'09:53',line:98.5}]}}};
const anchor=()=>w.ApexLevels(s,'CE',{sideWatch:watch}).anchor;
assert.equal(source().b,b);
assert.equal(source().a,a.anchors);
assert.equal(source().route,'backup');
assert.equal(anchor().matrix.swings.rows['25000|CE'].low.line,96);
watch.generation=1;
assert.equal(anchor().matrix.swings.rows['25000|CE'].low.line,96);
watch.generation=2;
assert.equal(anchor().matrix.swings.rows['25000|CE'].low.line,98.5);
a.anchors.generation=1;
assert.equal(anchor().matrix,undefined);
a.anchors.generation=2;
a.anchors.made-=3.51;
assert.equal(anchor().matrix,undefined);
a.anchors.made+=3.51;
a.anchors.marks['25000|CE'][1]-=6;
assert.equal(anchor().matrix.rows[1][1],undefined);
assert.equal(anchor().matrix.swings.rows['25000|CE'].low,undefined);
assert.equal(anchor().value,null);
w.ApexStocks.reset();
show(0,'CE',[eq(100)],[envelope(0)]);
const fallback=show(60,'CE',[eq(100.1)],[backup(60)]);
assert.equal(fallback.scope,'1/50 scored');
near(fallback.quality,.012);
assert.equal(show(60,'CE',[eq(100.1,2)],[backup(60)]).value,null);
w.ApexStocks.reset();
show(0,'CE',[eq(101)]);
assert.equal(show(60,'CE',[eq(102,2)]).value,null);
const noId=eq(101);delete noId.id;
assert.equal(show(60,'CE',[noId]).value,null);
w.ApexStocks.reset();
show(0,'CE',[eq(100)]);
show(1,'CE',[eq(100,1,14)]);
assert.equal(show(61,'CE',[eq(100.1)]).scope,'1/50 scored');
w.ApexStocks.reset();
// A stock price may be ten seconds old by its own stamp (was five).
show(0,'CE',[eq(100,1,9.1)]);
show(1,'CE',[eq(100,1,14)]);
assert.equal(show(61,'CE',[eq(100.1)]).value,null);
w.ApexStocks.reset();
show(0,'CE',[eq(101.5)],[envelope(0,'first')]);
show(600,'CE',[eq(100.7)],[envelope(600,'first')]);
show(840,'CE',[eq(100)],[envelope(840,'second')]);
// A new connection of the candle stream ('first' to 'second') keeps every
// interval whose two ends are candles of the same name and weight date.
const whole=envelope(900,'second');
const kept=show(900,'CE',[eq(100.01)],[whole]);
assert.equal(kept.attribution.filter(x=>x.windows===3).length,50);
near(kept.quality,1);near(kept.value,100);
assert.equal(kept.facts.record.bridged,50);
assert.doesNotMatch(kept.items.join('|'),/Primary at both 1m endpoints/);
// With no candle for S0 its own primary quote is used at both ends instead.
w.ApexStocks.reset();
const bare=(i,stream)=>{const e=envelope(i,stream);e.stocks[0]=['S0',2,'group0',null,null];return e;};
show(0,'CE',[eq(101.5)],[bare(0,'first')]);
show(600,'CE',[eq(100.7)],[bare(600,'first')]);
show(840,'CE',[eq(100)],[bare(840,'second')]);
const end=bare(900,'second');
const ce=show(900,'CE',[eq(100.01)],[end]);
const pe=show(900,'PE',[eq(100.01)],[end]);
assert.equal(ce.attribution.length,50);
assert.equal(ce.attribution.find(x=>x.sym==='S0').windows,3);
assert.match(ce.detail,/S0 reverses/);
assert.match(ce.items.join('|'),/Net by sector/);
assert.match(ce.items.join('|'),/Primary at both 1m endpoints · S0/);
for(const r of [ce,pe]){
  near(r.attribution.reduce((v,x)=>v+x.net,0),.2*r.quality*r.value);
  near(r.quality,1);
}
near(ce.value,-pe.value);
near(ce.attribution.find(x=>x.sym==='S0').net,-.136);
// A new main-feed connection drops the primary pair only. Candles from the
// separate stream are unaffected by it.
const changed=state(900,[eq(100.01)]);changed.reconnects=3;
const after=w.ApexStocks(changed,'CE');
assert.equal(after.scope,'49/50 scored');near(after.quality,.98);
console.log('PASS · generations, exact mark age, primary identity, backup roster, coherent history and signed attribution');
w.ApexStocks.reset();
show(0,'CE',[eq(101)]);
show(1,'CE',[eq(101,2)]);
assert.equal(show(61,'CE',[eq(102)]).value,null);
w.ApexStocks.reset();
