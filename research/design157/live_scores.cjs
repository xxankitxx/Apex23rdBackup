'use strict';
// Constructed data only. No server, state files, recorded prices, replay or broker.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),vm=require('node:vm');
const {report,snap}=require('./live_coverage.cjs');
const w={};
for(const id of ['flows','stocks','levels','model']){
  const p=path.resolve(__dirname,'../../apex/static/insight-'+id+'.js');
  vm.runInNewContext(fs.readFileSync(p,'utf8'),{window:w},{filename:p});
}
const {ApexFlows:flow,ApexStocks:stocks,ApexLevels:levels,ApexEvidence:engine}=w;
const near=(a,b)=>assert.ok(Number.isFinite(a)&&Math.abs(a-b)<1e-8, a+' vs '+b);
const K=25600;
const clock=i=>new Date(Date.UTC(2026,11,22,10,0,i)).toISOString().slice(0,19).replace('T',' ');
function make(i){
  const s=snap(i);
  return Object.assign(s,{now:clock(i),health:{lag_s:.2},champion:'demo',lot_size:65,book:{capital:100000},trades:[],
    fut_age:.1,greek_age_s:.2,fut_depth_age_s:.3,fut_bid:K,fut_ask:K+.1,
    fut_book:{ttq:1000+Math.floor(i)*65,imb_o:0,imb_q:0,sbo:8,sso:8},chain_stamp_s:s.published_s-i%90,
    chain_expiry:s.w0,pressure:{chain_age:i%90},
    chain:Array.from({length:21},(_,i)=>[K-500+i*50,5000,5000]),
    heroes:Array.from({length:10},(_,j)=>({rr:j%2?'PE':'CE',strike:K-100+50*Math.floor(j/2),
      id:j,ttq:1000+Math.floor(i)*65,depth_bid:100,bid:100,ask:100.1,age_s:.2,depth_age_s:.1,bqty:2000,depth_bqty:2000,
      sbo:8,sso:8,imb_q:0,imb_o:0,iv:15,vega:3}))});
}
const mark=h=>h.strike+'|'+h.rr;
const sign=h=>h.rr==='CE'?1:-1;
const go=(h,d)=>Object.assign(h,{depth_bid:100+d,bid:100+d,ask:100.1+d,imb_o:d,imb_q:d,sbo:8+d,sso:8-d});
const keys=Object.keys(report(0).anchors.marks).filter(k=>k!=='FUT');
assert.equal(keys.length,8);
function warm(n){
  flow.reset();
  for(let i=0;i<n;i++)flow.prepare(make(i));
  return make(n);
}
const read=(s,side='CE',strike=K)=>flow.prepare(s)(side,{qty:650,strike});
const pts=(r,b)=>r.quality*b*r.value/100;
const unit=30*Math.tanh(2)*Math.tanh(10);
for(const id of keys){
  const s=warm(10),h=s.heroes.find(r=>mark(r)===id);
  go(h,1);
  const asTarget=read(s,h.rr,h.strike).flow;
  near(pts(asTarget,30),.4*unit);
  const strike=h.strike===K?K-sign(h)*50:K;
  near(pts(read(s,h.rr,strike).flow,30),.05*unit);
  near(pts(read(s,sign(h)===1?'PE':'CE').flow,30),-.05*unit);
  h.depth_bid=88;
  near(read(s,h.rr,strike).flow.quality,.95);
  assert.equal(read(s,h.rr,h.strike).flow.essential,false);
}
{
  const s=warm(10);
  for(const h of s.heroes)go(h,sign(h));
  const ce=read(s).flow;
  near(pts(ce,30),.75*unit);
  near(pts(read(s,'PE').flow,30),-.75*unit);
  near(pts(read(s,'CE',K+100).flow,30),.75*unit);
  s.heroes[0].id=s.heroes[4].id;
  const dup=read(s).flow;
  near(dup.quality,.55);
  assert.equal(dup.essential,false);
}
{
  const s=warm(10);
  s.fut_bid++;s.fut_ask++;s.fut_book.imb_o=s.fut_book.imb_q=1;
  near(pts(read(s).flow,30),.25*unit);
  s.heroes[4].id=100;
  assert.equal(read(s).flow.essential,false);
}
for(let i=0;i<21;i++) {
  const s=warm(90);
  s.chain[i][1]-=2100;
  const batch=flow.prepare(s);
  const r=batch('CE',{strike:K-100}).position;
  // docs/183 E-02. A call OI fall of 2,100 on 105,000 with that contract's premium flat or not
  // published is the positioning proxy at half weight: 10 x 0.5 x 0.02 = 0.10. The old proxy
  // (every change in full, 0.20) is kept in the record and checked separately.
  near(r.value,100*Math.tanh(.10));near(r.quality,1);
  assert.equal(r.facts.record.oi_proxy_value,+(100*Math.tanh(.20)).toFixed(2));
  const sides=Object.fromEntries(r.facts.tables[1].rows.map(x=>[x[0],x]));
  near(sides.CE[7],-1050);near(sides.PE[7],0);near(sides.CE[4],-2100);near(sides.CE[6],0);
  assert.deepEqual([r.facts.record.oi_confirmed,r.facts.record.oi_half,r.facts.record.oi_set_aside],[0,1,0]);
  near(batch('CE',{strike:K+50}).position.value,r.value);
  near(batch('PE',{strike:K}).position.value,-r.value);
  // The aggregate takes exactly the row's points: 12 x quality x value / 100.
  const total=engine.assess({position:r},false,true);
  near(total.net,12*Math.tanh(.10));near(total.p,12*Math.tanh(.10));near(total.n,0);
}
// One explicit case for each weight at the five strikes that carry a premium.
for(const h of make(0).heroes.filter(h=>h.rr==='CE')){
  const at=(h.strike-(K-500))/50;
  // Weight 1: premium and residual IV both up while call OI falls, as covering would move them.
  let s=warm(90);s.chain[at][1]-=2100;
  Object.assign(s.heroes.find(x=>x.id===h.id),{depth_bid:102,bid:102,ask:102.1,iv:16});
  let r=read(s).position;
  near(r.value,100*Math.tanh(.20));near(r.facts.tables[1].rows[0][7],-2100);
  assert.deepEqual([r.facts.record.oi_confirmed,r.facts.record.oi_half,r.facts.record.oi_set_aside],[1,0,0]);
  near(engine.assess({position:r},false,true).net,12*Math.tanh(.20));
  near(read(s,'PE').position.value,-r.value);
  // Weight 0: premium and residual IV both down. The change is set aside, never flipped.
  s=warm(90);s.chain[at][1]-=2100;
  Object.assign(s.heroes.find(x=>x.id===h.id),{depth_bid:98,bid:98,ask:98.1,iv:14});
  r=read(s).position;
  assert.equal(r.value,0);near(r.facts.tables[1].rows[0][7],0);
  assert.deepEqual([r.facts.record.oi_confirmed,r.facts.record.oi_half,r.facts.record.oi_set_aside],[0,0,1]);
  assert.equal(r.facts.record.oi_proxy_value,+(100*Math.tanh(.20)).toFixed(2));
  near(engine.assess({position:r},false,true).net,0);
}
{
  const s=warm(90);
  s.spot=K+25; // exact half strike follows Python round-to-even
  s.chain[0][1]-=500; s.chain.at(-1)[1]+=500;
  const r=read(s).position;
  near(r.value,0);near(r.overlap,0);near(r.quality,1);
  const missing=make(91);delete missing.chain_stamp_s;
  assert.equal(read(missing).position.value,null);
  assert.equal(read(make(92)).position.value,null);
}
{
  const s=warm(90);
  s.chain[0][1]+=2100;s.chain.at(-1)[2]+=2100;
  const r=read(s).position;
  // Calls +2,100 and puts +2,100, both at half weight: -0.01 and +0.01 of their own OI.
  // They cancel in the value. Overlap = 12 x min x 100 x tanh(10 x 0.02) / 0.02 / 100 = 6 tanh(0.2).
  // With every change in full (the old proxy) it was 6 tanh(0.4).
  near(r.value,0);near(r.overlap,6*Math.tanh(.2));
  near(r.facts.tables[1].rows[0][7],1050);near(r.facts.tables[1].rows[1][7],1050);
  assert.equal(r.facts.record.oi_proxy_value,0);
  const total=engine.assess({position:r},false,true);
  near(total.net,0);near(total.p,6*Math.tanh(.2));near(total.n,6*Math.tanh(.2));
  const back=make(91);
  back.chain_stamp_s-=50;back.pressure.chain_age+=50;
  assert.equal(read(back).position.value,null);
  assert.equal(read(make(92)).position.value,null);
}
for(let i=0;i<10;i++){
  const s=warm(60),h=s.heroes[i];
  h.iv+=2;
  const r=read(s).sellers;
  if(h.strike===K)near(r.value,0);
  else assert.ok(Math.sign(h.strike-K)*r.value>49 && Math.abs(r.value)<=50);
  near(read(s,'PE').sellers.value,-r.value);
  near(r.quality,1);
}
{
  const s=warm(60);
  for(const h of s.heroes)h.iv+=h.strike>K?1:h.strike<K?1:0;
  const r=read(s).sellers;
  near(r.value,0);assert.ok(r.overlap>3.9 && r.overlap<=4);
  s.heroes.find(h=>h.strike===K).iv+=8;
  near(read(s).sellers.value,0);
  s.greek_age_s=4;
  assert.equal(read(s).sellers.value,null);
}
const stock=(i,price,side='CE')=>{
  const b=report(i);b.stocks.forEach(r=>r[4]=price); w.niftyBreadth=[b];
  return stocks(make(i),side);
};
for(const [prices,expected,opposition] of [
  [[100,100,100,101],12,0],[[100,100,101,101],5,0],[[100,101,101,101],3,0],
  [[100,99,98,100],4,8],[[100,100,100,100],0,0]
]){
  stocks.reset(); let r;
  [0,600,840,900].forEach((t,j)=>r=stock(t,prices[j]));
  near(r.quality,1);near(pts(r,20),expected);near(r.overlap,opposition);
  near(pts(stock(900,prices.at(-1),'PE'),20),-expected);
}
function zones(i,active,px,side='CE',overrides={}){
  const b=report(i);
  for(const k of keys)b.anchors.marks[k]=[active.includes(k)?px:104,b.made]; // print at this bucket boundary
  w.niftyBreadth=[b];
  return levels({...make(i),fut_age:null,...overrides},side,{}).structure;
}
for(const k of keys){
  levels.reset();
  for(const [i,px] of [104,104,100].entries())assert.equal(zones(i,[k],px).value,null);
  const r=zones(3,[k],103);
  assert.ok((k.endsWith('CE')?1:-1)*r.value>0);
  near(r.quality,.0125);
  near(zones(3,[k],103,'PE').value,-r.value);
  assert.equal(zones(4,[k],103,'CE',{reconnects:1}).value,null);
  // docs/183 C-01 and E-02 (insight-levels.js). The reconnect publication itself reads nothing.
  // Until docs/184 the next look read nothing either, because the whole record was wiped. The
  // dated, completed defence now stays: same value, a little older, so never a higher quality.
  const next=zones(5,[k],103);
  near(next.value,r.value);assert.ok(next.quality>0&&next.quality<=r.quality);
}
{
  levels.reset();let r;
  [104,104,100,103].forEach((px,i)=>r=zones(i,keys,px));
  near(r.value,0);near(r.quality,.10);assert.ok(r.overlap>0);
  // A six-second silence is an unobserved interval, not a new session (docs/183 C-01). Until
  // docs/184 it wiped the record. The completed tests stay, older, with both sides still shown.
  const late=zones(9,keys,103);
  near(late.value,0);assert.ok(late.quality>0&&late.quality<=r.quality);assert.ok(late.overlap>0&&late.overlap<=r.overlap);
}
{
  // Unusual non-round pivot 103. The confirmation at 75s must receive no credit.
  levels.reset();const id=keys[0];
  for(let i=0;i<77;i++)assert.equal(zones(i,[id],[108,106,103,106,108,108][Math.floor(i/15)]).value,null);
  assert.equal(zones(77,[id],103).value,null);
  assert.ok(zones(78,[id],106).value>0);
}
const ids=['anchor','stocks','flow','position','structure','sellers'];
{
  // Same option bracketed by two different opening lines. Its net is flat
  // but both sides must remain visible, within the half-point family cap.
  const b=report(60),a=b.anchors;
  a.marks={'25600|CE':[100,a.made-.1]};
  a.options={'25600|CE':[99,101,101]};
  a.swings=null;
  w.niftyBreadth=[b];
  const anchor=levels(make(60),'CE',{}).anchor;
  const out=engine.assess({anchor},false,true);
  near(out.net,0);near(out.p,.25);near(out.n,.25);near(out.coverage,.5);
}
const all=value=>Object.fromEntries(ids.map(id=>[id,{value,quality:1}]));
for(const [i,id] of ids.entries()){
  const x=all(0);
  x[id].overlap=999;
  const r=engine.assess(x,true,false);
  near(r.p,engine.budgets[i]/2);near(r.n,r.p);near(r.net,0);
  near(r.conflict,1);near(r.coverage,100);
}
const split=all(0);
for(const id of ids)split[id].overlap=100;
let r=engine.assess(split,true,false);
near(r.p,50);near(r.n,50);near(r.score,0);assert.ok(r.contested);
assert.match(engine.describe(r),/offsetting/);
let seed=17;
const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
for(let i=0;i<10000;i++){
  const x=all(0);let expected=0;
  for(const [j,id] of ids.entries()){
    const value=random()*200-100,quality=random();
    x[id]={value,quality,overlap:random()*20};
    expected+=value*quality*engine.budgets[j]/100;
  }
  const a=engine.assess(x,true,false);
  assert.ok(a.p>=0 && a.n>=0 && a.p+a.n<=a.coverage+1e-9 && a.coverage<=100);
  near(a.net,expected);
  near(a.lo,expected+a.coverage-100);near(a.hi,expected+100-a.coverage);
  for(const [p,n,q] of engine.split(a.rows))assert.ok(p+n<=q+1e-9);
  assert.equal(a.score===null,a.coverage<75);
}
{
  let prepared=0;const orig=flow.prepare;
  flow.prepare=s=>{prepared++;return orig(s);};
  const m=engine.create();
  const send=(i,opts={})=>{
    w.niftyBreadth=[report(i)];
    return m.next({...make(i),...opts},'CE');
  };
  for(let i=0;i<=90;i++)send(i);
  assert.equal(prepared,91);
  const t=make(90).published_s;
  const pos={rr:'CE',key:'NIFTY|OPT|2026-12-22|25600|CE',qty:650,strike:K,
    id:make(90).heroes.find(h=>h.rr==='CE' && h.strike===K).id,
    trigger_t:t+.2,t_in:t+.5,src:'demo'};
  const held=send(91,{pos}), frozen=JSON.stringify(held.reviews[0].entry);
  assert.equal(held.reviews[0].entry.split.length,6);
  const outside=send(92,{pos,heroes:[]});
  assert.equal(outside.current.score,null);
  near(outside.current.rows[2].quality,.25);
  near(outside.current.rows[3].quality,1);
  assert.equal(JSON.stringify(outside.reviews[0].entry),frozen);
  const stopped=send(93,{pos,health:{lag_s:7}});
  assert.equal(stopped.current.coverage,0);
  assert.equal(JSON.stringify(stopped.reviews[0].entry),frozen);
  assert.equal(send(94).current.rows[2].quality,0);
}
console.log('PASS independent contributions, 8 premiums, futures, 21 strikes, 10 IV legs, 50 constituents, 10,000 score invariants, publication reuse and frozen entries.');
