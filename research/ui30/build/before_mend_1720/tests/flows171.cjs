'use strict';
// Constructed publications only. No account, recording, service or network.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const window={ApexLevels:{cross:()=>null}};
for(const name of ['flows','research']){
  const filename=path.resolve(__dirname,'../apex/static/insight-'+name+'.js');
  vm.runInNewContext(fs.readFileSync(filename,'utf8'),{window},{filename});
}
const flow=window.ApexFlows,R=window.ApexResearch;
const day='2026-12-22',T=Date.parse(day+'T10:00:00+05:30')/1000,K=25000;
const key=(k,rr)=>'NIFTY|OPT|'+day+'|'+k+'|'+rr;
function make(i,atm=K){
  const t=T+i;
  const heroes=[-100,-50,0,50,100].flatMap(n=>['CE','PE'].map(rr=>{
    const strike=atm+n;
    return {rr,strike,id:2*strike+Number(rr==='CE'),ttq:500+Math.floor(i),age_s:.2,depth_age_s:.2,
      bid:100,depth_bid:100,ask:101,depth_bqty:200,bqty:200,aqty:200,sbo:4,sso:5,imb_q:0,imb_o:0,iv:15,vega:2};
  }));
  return {now:day+' 10:00:00',mode:'live',feed:'LIVE',published_s:t,atm,w0:day,w1:'2026-12-29',heroes,
    reconnects:0,health:{lag_s:.1},blackout:{on:false,gaps_today:0},fut_age:.1,fut_bid:K,fut_ask:K+1,
    greek_age_s:.3,lot_size:65,slice_limit:1755,book:{capital:14000},chain_stamp_s:T+(i>=90?90:0),
    pressure:{chain_age:i<90?i:i-90,pair_skew_s:2},chain_expiry:day,
    chain:[K-50,K,K+50].map(k=>[k,100,100+(i>=90?2:0)])};
}
function hold(s,rr='CE',k=K){
  s.pos={id:2*k+Number(rr==='CE'),rr,strike:k,key:key(k,rr),qty:130,t_in:s.published_s-1,
    trigger_t:s.published_s-1.5,entry:90,src:'constructed'};
  return s;
}
const hero=s=>s.heroes.find(h=>h.id===s.pos.id);
const read=s=>flow(s,s.pos?.rr||'CE',{qty:130});
function warm(n){
  flow.reset();
  for(let i=0;i<n;i++)flow.prepare(make(i));
}
function view(s,d,hist=R.create(),term){
  const t=s.published_s,p=s.pos,k=p.strike+'|'+p.rr;
  const current={at:t,side:p.rr,strike:p.strike,qty:p.qty,coverage:0,score:null,net:0,
    rows:[15,20,30,12,15,8].map(budget=>({budget,value:null,quality:0}))};
  const context={depth:{[k]:d},terms:{[day]:{[k]:term}}};
  const b={day,made:t,anchors:{day,made:t,expiry:day,generation:s.reconnects,context}};
  return hist.sample(s,{current},b);
}
const book=t=>({received:t,stamp:t,volume:1,bids:[[100,200,2],[99,200,3]],asks:[[101,200,2]]});
let cases=0;
function test(label,fn){
  try{fn();cases++;}catch(e){console.error(label);throw e;}
}
for(const rr of ['CE','PE']){
  test(rr+' full top and independent estimate',()=>{
    warm(10);
    const s=hold(make(10),rr),a=view(s),r=a.rows[0];
    assert.equal(read(s).flow.essential,true);
    assert.equal(r.source,'Engine top bid');assert.equal(r.bid,100);assert.equal(r.rank,null);
    assert.equal(r.grade,null);assert.equal(r.depthAt,T+9.8);assert.equal(a.peak.price,100);
    assert.equal(r.netRs,+((100-90)*130-R.fees(130,13000,false,1755)-R.fees(130,11700,true,1755)).toFixed(3));
    assert.equal(view(s,undefined,undefined,[99,101,T+10]).rows[0].bid,undefined);
  });
  for(const mutate of [
    s=>s.pos.id++,s=>s.pos.mark_stale=true,s=>s.pos.t_in=s.published_s+1,
    s=>hero(s).age_s=1.1,s=>hero(s).depth_age_s=1.1,s=>hero(s).depth_bid=99,
    s=>hero(s).depth_bqty=129,s=>hero(s).bqty=1,s=>s.heroes.push({...hero(s)}),
    s=>s.heroes[0].id=s.pos.id,s=>s.heroes[0].key=s.pos.key,
    s=>hero(s).expiry=s.w1,s=>s.pos.id=hero(s).id=false
  ])test(rr+' '+mutate,()=>{
    warm(10);
    const s=hold(make(10),rr);mutate(s);
    assert.equal(read(s).flow.essential,false);
    const a=view(s);assert.equal(a.rows[0].bid,undefined);assert.equal(a.peak,null);
  });
  test(rr+' thinner replacement and post-fill recovery',()=>{
    const s=hold(make(10),rr),hist=R.create(),d=book(T+9.5);
    assert.equal(view(s,d,hist).rows[0].bid,100);
    hero(s).depth_bqty=1;
    const a=view(s,d,hist);
    assert.equal(a.rows[0].bid,undefined);assert.equal(a.peak.price,100);
    d.stamp=d.received=T+9.9;d.bids[0][1]=1;
    assert.equal(view(s,d,hist).rows[0].bid,99.008);
    s.pos.t_in=T+9.95;assert.equal(view(s,d,hist).peak,null);
  });
  test(rr+' outside band has no target vote',()=>{
    const dir=rr==='CE'?1:-1,k=K-100*dir;
    warm(10);
    const s=hold(make(10,K+50*dir),rr,k),d=book(T+10),q=[100,101,T+10];
    assert.equal(read(s).flow.essential,false);
    assert.equal(view(s,d,undefined,q).rows[0].bid,100);
    s.heroes.push(make(10).heroes.find(h=>h.id===s.pos.id));
    assert.equal(read(s).flow.essential,false);
    assert.equal(view(s,d,undefined,q).rows[0].bid,undefined);
  });
}
test('choose the latest causal endpoint when both stored observations precede the cut',()=>{
  flow.reset();
  for(const i of [.1,.3,4,8]){const s=make(i);if(i===.1)s.heroes=[];flow.prepare(s);}
  const r=read(make(10.5)).flow;
  assert.equal(r.essential,true);assert.equal(r.flowProof.baseline,T+.3);
});
test('IV uses only matching wings and valid forward prices',()=>{
  warm(60);
  const s=make(60);s.heroes[0].id=s.heroes[1].id;
  assert.equal(read(s).sellers.quality,.5);
  s.fut_ask='25001';assert.equal(read(s).sellers.value,null);
});
test('REST age plus leg gap uses actual publication clock',()=>{
  warm(90);assert.ok(read(make(90)).position.value>0);
  for(let i=91;i<=223;i++)flow.prepare(make(i));
  const s=make(224);s.pressure.chain_age=133;
  assert.equal(read(s).position.value,null);
});
test('deferred evaluation cannot borrow a newer REST receipt or lose its IV window',()=>{
  warm(89);
  const pending=flow.prepare(make(89));
  for(let i=90;i<=100;i++)flow.prepare(make(i));
  const older=pending('CE',{qty:130});
  assert.equal(older.position.value,null);
  assert.equal(older.sellers.quality,1);
});
test('a regressed quote receipt cannot explain a depth pulse',()=>{
  const events=new Map(),d=book(T);
  const previous=R.bookEvents({depth:{key:d}},new Map(),events,T).now;
  const fresh=book(T+1);fresh.bids[0][1]=10;fresh.volume=2;
  assert.equal(R.bookEvents({depth:{key:fresh}},previous,events,T+1).rows[0].pulses.length,1);
  fresh.received=T-.1;
  assert.equal(R.bookEvents({depth:{key:fresh}},previous,events,T+1).rows[0].pulses.length,0);
});
test('field OI and calendar marks must predate their source envelope',()=>{
  const quote=(t,base)=>({t,made:t,oi:{[day]:{'25000|CE':[base,t],'25000|PE':[100,t]}},
    terms:{[day]:{'25000|CE':[100,101,t]},'2026-12-29':{'25000|CE':[103,104,t]}}});
  const now=quote(T,90),old=quote(T-60,100);
  assert.equal(R.termView(now,T,K,old)[0].dc,-10);
  assert.equal(R.termChanges(now,make(0),old).calendars.length,1);
  old.made-=1;assert.equal(R.termView(now,T,K,old)[0].dc,null);
  assert.equal(R.termChanges(now,make(0),old).calendars.length,0);
  now.made-=1;assert.equal(R.termView(now,T,K,old).length,0);
});
for(const rr of ['CE','PE']){
  test('a stale '+rr+' disables the held bid without erasing independent histories',()=>{
    warm(91);
    const s=hold(make(91),rr);s.pos.mark_stale=true;
    const bad=read(s);
    assert.equal(bad.flow.essential,false);
    assert.equal(bad.flow.bidQty,null);
    assert.ok(bad.position.quality>0);
    const fresh=hold(make(92),rr);fresh.pos={...s.pos,mark_stale:false};
    const r=read(fresh);
    assert.ok(r.flow.essential && r.position.quality>0 && r.sellers.quality>0);
    // docs/183 C-01. A reconnect is an interruption. The queue baseline and the wing IV
    // window go. The two dated REST polls stay (before doc 184 they were wiped as well).
    const reset=hold(make(93),rr);reset.reconnects++;
    const clean=read(reset);
    assert.equal(clean.flow.essential,false);
    assert.equal(clean.flow.value,null);
    assert.ok(clean.position.quality>0);
    assert.equal(clean.sellers.quality,0);
    // The explicit interrupt the shared model calls leaves the same state.
    flow.interrupt();
    const again=read(hold(make(94),rr));
    assert.ok(again.position.quality>0);assert.equal(again.flow.value,null);assert.equal(again.sellers.quality,0);
    // A full reset still wipes everything.
    flow.reset();
    const wiped=read(hold(make(95),rr));
    assert.equal(wiped.position.quality,0);assert.equal(wiped.flow.value,null);assert.equal(wiped.sellers.quality,0);
  });
}
console.log('PASS '+cases+' constructed flow, clock, fill and liquidity cases');
