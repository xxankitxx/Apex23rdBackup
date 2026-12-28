'use strict';
// No app, engine, data files, or sockets. Independent synthetic observations.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const file = path.join(__dirname,'../../apex/static/insight-flows.js');
const context = {window:{}};
vm.runInNewContext(fs.readFileSync(file,'utf8'),context,{filename:file});
const flow = context.window.ApexFlows;
const expiry = '2026-12-22', K = 25100, start = 1800000000;
const strikes = [-100,-50,0,50,100].map(x=>x+K);
function frame(t) {
  const heroes = strikes.flatMap(strike => ['CE','PE'].map(rr=>({
    ttq:1000+Math.floor(t)*65, id:2*strike+(rr==='CE'?1:0), strike, rr, age_s:.2, depth_age_s:.3, bid:100, ask:100.1, bqty:650, aqty:325,
    imb_q:0, imb_o:0, sbo:5, sso:5, iv:15, vega:3, depth_bid:100, depth_bqty:650
  })));
  return {published_s:start+t, mode:'live', feed:'LIVE', w0:expiry, now:'2026-12-21 10:10:00', heroes, atm:K,
    greek_age_s:.4, fut_book:{ttq:1000+Math.floor(t)*65,imb_q:0, imb_o:0, sbo:5, sso:5}, fut_bid:K, fut_ask:K+.1, fut_age:.4, fut_depth_age_s:.2,
    chain_expiry:expiry, chain_stamp_s:start+t-t%90, pressure:{chain_age:t%90}, chain:strikes.map(k=>[k,10000,10000,0,0])};
}
function held(s, rr='CE', strike=K) {
  s.pos = {rr, strike, key:['NIFTY','OPT',expiry,strike,rr].join('|'), expiry, qty:650};
  return s;
}
function move(r, d) {
  Object.assign(r,{depth_bid:r.bid+d, bid:r.bid+d, ask:r.ask+d, imb_q:d*.5, imb_o:d*.5, sbo:5+d, sso:5-d});
}
const get = (s,rr='CE',k=K)=>s.heroes.find(r=>r.rr===rr && r.strike===k);
function warm(n) {
  flow.reset();
  for (let i=0; i<n; i++) flow(frame(i),'CE');
  return frame(n);
}
const args={qty:650};
const read = s=>flow(s,'CE',args);
const run = s=>read(s).flow;
function absent(r) { assert.equal(r.value,null); assert.equal(r.quality,0); }
const copy=o=>JSON.parse(JSON.stringify(o));
let s=warm(0);
let r=read(s);
Object.values(r).forEach(absent);
assert.equal(r.flow.essential,false);
s=warm(10);
r=run(s);
assert.equal(r.value,0);
assert.equal(r.quality,1);
assert.equal(r.ready,true);
assert.equal(r.essential,true);
assert.equal(r.bidQty,650);
assert.equal(r.fullBid,100);
assert.equal(flow(s,'CE').flow.essential,false);
assert.equal(flow(s,'CE',{qty:651}).flow.fullBid,null);
assert.equal(flow(s,'CE',{qty:651}).flow.ready,true);
assert.equal(flow(s,'CE',{qty:0}).flow.essential,false);
assert.equal(flow(s,'CE',{qty:-50}).flow.essential,false);
assert.equal(flow(s,'CE',{qty:'650'}).flow.essential,false);

// The premium bought must rise for a directional long. Reversing futures and
// the opposite premium also reverses the directional evidence.
move(get(s),1); move(get(s,'PE'),-1);
s.fut_bid++; s.fut_ask++; s.fut_book.imb_q=s.fut_book.imb_o=.5;
const saved=JSON.stringify(s);
const near=(a,b)=>assert.ok(Number.isFinite(a)&&Math.abs(a-b)<1e-8,a+' vs '+b);
const unit=100*Math.tanh(1)*Math.tanh(10);
near(run(s).value,.70*unit);
near(flow(s,'PE',args).flow.value,-.70*unit);
near(flow(s,'CE',{strike:K+100,qty:650}).flow.value,(.25+.35*2/8)*unit);
assert.equal(JSON.stringify(s),saved);
assert.equal(run(held(copy(s),'CE',K+50)).strike,K+50);
assert.equal(run(held(copy(s),'CE',K+150)).essential,false);
function peersOnly(r) {
  assert.equal(r.ready,false);
  assert.equal(r.essential,false);
  near(r.quality,.60);
  near(r.value,unit*.30/.60);
}
near(flow(held(copy(s),'PE'),'PE').flow.value,-.70*unit);
assert.equal(run(held(copy(s),'PE')).value,null);
const thin=held(copy(s)); thin.pos.qty=700;
for (const inconsistent of [{depth_bid:90}, {depth_bqty:649}, {depth_bqty:null}]) {
  const conflict=held(copy(s));
  Object.assign(get(conflict),inconsistent);
  assert.equal(run(conflict).essential,false);
}
assert.equal(run(thin).essential,false); // aux cannot override held size
const wrong=held(copy(s)); wrong.pos.key='NIFTY|OPT|2026-12-29|25100|CE';
absent(run(wrong));
for (const field of ['age_s','depth_age_s']) {
  for (const age of [null,undefined,NaN,Infinity,-1,3.01,'0']) {
    const bad=copy(s); get(bad)[field]=age;
    peersOnly(run(bad));
  }
}
for (const change of [{bid:null},{ask:NaN},{sbo:0},{sso:null},{imb_q:2},{bid:102,ask:100}]) {
  const bad=copy(s); Object.assign(get(bad),change); peersOnly(run(bad));
}
const dupe=copy(s); dupe.heroes.push(get(dupe)); peersOnly(run(dupe));
const incomplete=copy(s); incomplete.fut_age=null; get(incomplete,'PE').depth_age_s=4;
near(run(incomplete).quality,.70);
near(run(incomplete).value,.40/.70*unit);
const wide=copy(s); wide.fut_ask+=31;
near(run(wide).quality,.75);
const staticBid=copy(incomplete); get(staticBid).depth_bid=get(staticBid).bid=100;
assert.equal(run(staticBid).value,0);
const staticMid=copy(incomplete); get(staticMid).depth_bid=get(staticMid).bid=99; get(staticMid).ask=101.1;
assert.equal(run(staticMid).value,0);
const reverted=copy(incomplete); get(reverted).depth_bid=get(reverted).bid=98; get(reverted).ask=98.1;
assert.equal(run(reverted).value,0);
const missing=copy(s); missing.heroes=[];
near(run(missing).quality,.25);
near(run(missing).value,unit);
assert.equal(run(missing).essential,false);
assert.equal(run(missing).ready,false);

// OI is an independent REST observation. Do not give credit for fresh
// websocket messages, ATM shifts, day-to-date deltas, or rolls in place.
s=warm(89); get(s).oi_chg=999999; s.chain[2][3]=-2000;
absent(read(s).position);
// docs/183 E-02. One fall of 1,000 in call OI on 50,000 at the centre strike, once per weight.
// Weight 1/2: that contract's premium and IV did not move, so the fall is the positioning proxy
// at half weight. 10 x 0.5 x 1000/50000 = 0.1. Before docs/182 every change counted in full (0.2).
const weightOf=p=>p.facts.tables[0].rows.find(r=>r[0]===K+'CE')[8];
const counted=(p,rr)=>p.facts.tables[1].rows.find(r=>r[0]===rr)[7];
s=frame(90); s.chain[2][1]-=1000;
const pos=read(s).position;
near(pos.value,100*Math.tanh(.1));
assert.equal(weightOf(pos),'\u00d7\u00bd proxy');
near(counted(pos,'CE'),-500); near(counted(pos,'PE'),0);
// The old proxy number, every change at full weight, is still computed and kept in the record.
assert.equal(pos.facts.record.oi_proxy_value,+(100*Math.tanh(.2)).toFixed(2));
assert.equal(pos.facts.record.oi_proxy_value,19.74);
near(pos.quality,5/21);
near(flow(s,'PE').position.value,-pos.value);
assert.equal(read(s).flow.value,0);
assert.equal(read(s).sellers.value,0);
const same=frame(91); same.chain[2][1]=9876;
near(read(same).position.value,pos.value);
same.chain=[];
absent(read(same).position);
// Weight 1: the same fall with that call's premium and residual IV both up, as covering would
// move them. It counts in full and earns the earlier number, now on evidence.
s=warm(90); s.chain[2][1]-=1000; Object.assign(get(s),{bid:102,depth_bid:102,ask:102.1,iv:16});
r=read(s).position;
near(r.value,100*Math.tanh(.2));
assert.equal(weightOf(r),'\u00d71 confirmed'); near(counted(r,'CE'),-1000);
assert.equal(r.facts.record.oi_proxy_value,19.74);
near(flow(s,'PE').position.value,-r.value);
// Weight 0: premium and residual IV both down, as buyers leaving would move them. Set aside.
s=warm(90); s.chain[2][1]-=1000; Object.assign(get(s),{bid:98,depth_bid:98,ask:98.1,iv:14});
r=read(s).position;
assert.equal(r.value,0);
assert.equal(weightOf(r),'\u00d70 set aside'); near(counted(r,'CE'),0);
assert.equal(r.facts.record.oi_proxy_value,19.74);
near(r.quality,5/21);
s=warm(90); s.chain[0][1]-=1000; s.chain[1][1]+=1000;
assert.equal(read(s).position.value,0);
// A put fall of 1,000 on 40,000 at half weight: 10 x 0.5 x 1000/40000 = 0.125. Old proxy 0.25.
s=warm(90); s.chain[2][2]-=1000; s.chain.pop();
r=read(s).position;
near(r.value,-100*Math.tanh(.125));
near(counted(r,'PE'),-500); near(counted(r,'CE'),0);
assert.equal(r.facts.record.oi_proxy_value,-(+(100*Math.tanh(.25)).toFixed(2)));
near(r.quality,4/21);
s=warm(90); s.chain[2][1]=0; absent(read(s).position);
s=warm(90); s.chain.push(s.chain[2]); absent(read(s).position);
s=warm(90); s.chain_expiry='2026-12-29'; absent(read(s).position);
s=warm(90); s.pressure.chain_rejected='unreadable'; absent(read(s).position);
s=warm(90); s.pressure.chain_age=140; absent(read(s).position);
s=warm(90); s.pressure.pair_skew_s=6; absent(read(s).position);
s=warm(90); s.pressure.pair_skew_s=-1; absent(read(s).position);
s=warm(90); s.pressure.pair_skew_s=.1; s.chain[2][1]-=1000; assert.ok(read(s).position.value>0);
s=warm(90); s.pressure.chain_age=-1; absent(read(s).position);
s=warm(90); s.pressure.chain_age=90; absent(read(s).position);

// OI, queue and common volatility shocks must not trigger a seller inference.
s=warm(60); s.heroes.forEach(h=>h.iv+=2);
assert.equal(read(s).sellers.value,0);
move(get(s),1); assert.equal(read(s).sellers.value,0);
get(s,'CE',K+50).iv+=1;
r=read(s).sellers;
assert.ok(r.value>0 && r.value<=100);
assert.equal(r.quality,1);
assert.equal(flow(s,'PE').sellers.value,-r.value);
const noWings=copy(s); get(noWings,'PE',K-100).age_s=4;
near(read(noWings).sellers.quality,.75);
get(noWings,'CE',K-100).age_s=4;
near(read(noWings).sellers.quality,.5);
const conflict=copy(s); get(conflict,'PE',K-100).iv+=1;
near(read(conflict).sellers.value,0);
assert.ok(read(conflict).sellers.overlap>0);
const old=copy(s); get(old,'CE',K+50).age_s=4;
near(read(old).sellers.quality,.75);
near(read(old).sellers.value,0);
const noVega=copy(s); get(noVega,'PE',K).vega=0;
near(read(noVega).sellers.quality,.5);
get(noVega,'CE',K).vega=0;
absent(read(noVega).sellers);
const changedATM=copy(s); changedATM.atm+=50;
near(read(changedATM).sellers.quality,.5);
const tooSmall=copy(s); get(tooSmall,'CE',K+50).iv-=.99;
assert.equal(read(tooSmall).sellers.value,0);
const quiet=copy(s); quiet.heroes.forEach(h=>h.iv-=3); // same residual shape
near(read(quiet).sellers.value,r.value);

for (const change of [
    {published_s:null}, {published_s:start-1}, {published_s:start+500},
    {w0:'2026-12-29'}, {w0:'2026-12-15'}, {health:{lag_s:6}}, {feed:'RECONNECTING'}, {blackout:{on:true}},
    {now:'2026-12-22 10:10:00'}
  ]) {
  s=warm(91); Object.assign(s,change);
  Object.values(read(s)).forEach(absent);
}
// docs/183 C-01. A reconnect is an interruption, not a new session. The queue baseline and the
// wing IV window are dropped. The two dated REST polls stay (before docs/184 they went as well).
s=warm(91); s.reconnects=1;
r=read(s);
absent(r.flow); absent(r.sellers);
assert.equal(r.position.value,0); near(r.position.quality,5/21);
flow.reset();
absent(read(frame(91)).position);
flow.reset();
Object.values(read(frame(500))).forEach(absent);

// Doc 165. Unchanged convex surface in strike-minus-forward coordinates.
for(const [beta,c] of [[0,.0001],[.005,.00005]]){
  flow.reset();
  for(let t=0;t<=60;t++){
    const s=frame(t), shift=t===60?20:0;
    s.fut_bid+=shift;s.fut_ask+=shift;
    for(const row of s.heroes){
      const x=row.strike-K-shift;
      row.iv=15-beta*x+c*x*x;
    }
    const v=read(s).sellers;
    if(t===60){near(v.value,0);near(v.quality,1);}
  }
}
s=warm(60);
for(const h of s.heroes) if(h.strike<K) h.iv-=1;
assert.ok(read(s).sellers.value>0);
s=warm(10);
get(s).ttq=1000;
move(get(s),1);
near(run(s).value,0);
s=warm(10);
for(const h of s.heroes)move(h,1);
near(run(s).value,0);near(flow(s,'PE',args).flow.value,0);
flow.reset();
for(let t=0;t<=91;t++){
  const z=frame(t);
  z.chain=Array.from({length:21},(_,i)=>[K-500+50*i,10000,10000]);
  z.spot=K+(t===91?50:0);
  if(t>=90){z.chain[0][1]-=2000;z.chain[20][1]+=2000;}
  const oi=read(z).position;
  if(t>=90){near(oi.value,0);near(oi.quality,1);}
}
// Clock regresses. Discard that poll, then require two new, monotonic timestamps.
for(const [t,stamp] of [[92,65],[93,66],[94,70]]){
  const z=frame(t);z.chain_stamp_s=start+stamp;z.pressure.chain_age=t-stamp;
  const oi=read(z).position;
  if(t===94)near(oi.value,0);else absent(oi);
}
flow.reset();
for(const t of [.1,.9,4,8,10.2]) {
  const r=run(frame(t));
  if(t===10.2)assert.equal(r.ready,true);
}
console.log("PASS translated convex smile, falling wing, no-fill and common queue moves, frozen OI band, receipt reset and subsecond baseline.");
console.log('PASS: live queue, size, side, strike, OI, seller residuals, duplicates, missing data, session continuity.');
