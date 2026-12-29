'use strict';
// Hand-built observations only. The same quote, ranking and fee code as the
// observer; no network, engine, broker, clock or archived market input.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const w={};
for(const f of ['insight-flows','insight-levels','insight-research','sr-history','sr-paper'])
  new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/'+f+'.js'),'utf8'))(w);
const day='2026-12-29', base=Date.parse(day+'T10:20:00+05:30')/1000;
const settings={start:100000,stop:10,target:20,hold:1800,entry:'09:25',zeroEnd:'14:45',zeroFlat:'15:00',flat:'15:40'};
const clone=x=>JSON.parse(JSON.stringify(x)),cash=x=>Math.round((x+Number.EPSILON)*100)/100;
function rig(right='CE',measure=null){
  const sign=right==='CE'?1:-1;
  const raw=w.ApexSRPaper.create(settings),weighted=w.ApexSRPaper.create({...settings,ranking:'weighted'});
  raw.reset(day);weighted.reset(day);
  const history=w.ApexSRHistory.create();
  function see(i,value,quality=.5,bid=99,{qty=4000,age=.1,gap=0,terminal=false,rawOnly=false,staleRow=false}={}){
    const t=base+i,ask=bid+1;
    const depth={stamp:t-age,received:t-age,bids:[[bid,qty]],asks:[[ask,qty]]};
    const anchors={day,expiry:day,generation:gap,made:t-.05,context:{depth:{['25000|'+right]:depth}}};
    w.niftyBreadth=[{day,made:t-.05,anchors}];
    const hero={strike:25000,rr:right,id:2,bid,ask,bqty:qty,aqty:qty,age_s:age,depth_age_s:age,
      depth_bid:bid,depth_bqty:qty};
    const s={mode:'live',feed:'LIVE',phase:'CTS',now:new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' '),
      w0:day,health:{lag_s:0},heroes:[hero],lot_size:65,slice_limit:1755,atm:25000,
      fut_ltp:25000+sign*i,fut_age:.1,fut_trade_stamp_s:t-.1,fut_trade_age_s:.1,spot:24980,spot_range:{age:.1},
      published_s:t,reconnects:gap,book:{capital_exact:1},pos:{key:'unrelated',qty:1}};
    const r={id:'structure',budget:15,value,quality,points:15*quality*value/100};
    history.observe(s,{side:right,at:t,rows:[null,null,null,null,r]});
    const ranks=history.snapshot();
    const source=rawOnly?{...ranks,supportPoints:undefined,resistancePoints:undefined}:staleRow?
      {...ranks,rows:[{...ranks.rows[0],at:t-1}]}:ranks;
    // Alternate an identical but separately allocated packet with the shared
    // immutable publication. Neither the packet copy nor ranking work is timed.
    const share=!measure||Math.round(i*20)%2===0, other=share?s:{...s};
    const start=measure&&i>=53?process.hrtime.bigint():null;
    raw.observe(s,source,terminal);
    weighted.observe(other,source,terminal);
    if(start!==null)measure[Number(share)].push(Number(process.hrtime.bigint()-start)/1000);
    return [raw.snapshot(),weighted.snapshot()];
  }
  // Establish five distinct observations, with the fifth weakest.
  for(let i=0;i<5;i++)see(-6+i,65-i);
  assert.equal(raw.snapshot().arm,null);
  assert.equal(weighted.snapshot().arm,null);
  return {see,raw,weighted,sign};
}

assert.throws(()=>w.ApexSRPaper.create({...settings,ranking:'typo'}),/ranking/);
for(const right of ['CE','PE']){
  const {see,raw,weighted,sign}=rig(right);
  const [r,p]=see(0,50,.9);
  assert.equal(r.arm,null,'lower raw value stays out of the raw top five');
  assert.equal(p.arm.score,sign*50);
  assert.equal(p.arm.points,sign*6.75);
  assert.equal(p.arm.rr,right);
  assert.equal(p.ranking,'weighted');
  assert.equal(r.ranking,'raw');
  assert.deepEqual(JSON.parse(p.policy),[...JSON.parse(r.policy),'weighted']);
  see(1,50,.9,102);
  assert.equal(p.pending.action,'buy');
  assert.equal(p.pending.points,sign*6.75);
  see(2,50,.9,104,{qty:65});
  assert.equal(p.pos,null,'a partial lot queue cannot downsize the trade');
  see(3,50,.9,104,{age:2.1});
  assert.equal(p.pos,null,'old depth cannot fill');
  see(4,50,.9,104);
  assert.equal(p.pos.points,sign*6.75);
  assert.equal(p.pos.qty,14*65);
  assert.equal(p.pos.entry,105);
  const fee=(qty,px,buy)=>1.18*(20*Math.ceil(qty/1755)+qty*px*.0003563)+qty*px*(buy ? .00003 : .0015);
  const buy=cash(fee(910,105,true));
  assert.equal(p.pos.buyFee,buy);
  assert.ok(910*105+buy<=p.cash && 975*105+fee(975,105,true)>p.cash);
  assert.equal(r.pos,null);
  see(5,50,.9,133);
  assert.equal(p.pending.action,'sell');
  assert.equal(p.pending.points,sign*6.75);
  see(6,50,.9,131,{qty:65});
  assert.equal(p.closed,0);
  see(7,50,.9,132);
  assert.equal(p.closed,1);
  assert.equal(p.trades[0].exit,132);
  assert.equal(p.trades[0].points,sign*6.75);
  assert.equal(p.fees,cash(buy+fee(910,132,false)));
  assert.equal(p.cash,cash(100000+910*(132-105)-p.fees));
  assert.equal(r.cash,100000);
  assert.equal(r.closed,0);
  assert.equal(raw.events().some(e=>e.kind==='sold'),false);
  assert.equal(weighted.events().filter(e=>e.kind==='sold').length,1);
  // Raw-only outlier despite maximum raw rank. Its coverage barely qualifies.
  see(8,95,.2);
  assert.equal(r.arm.rr,right);
  assert.equal(r.arm.points,sign*2.85);
  assert.equal(p.arm,null);
  see(9,95,.2,102,{gap:1});
  assert.equal(r.arm,null);
  assert.equal(r.pending,null);
  // After a winner, a common new signal must size each account on its own cash.
  see(10,98,1,99,{gap:1});
  see(11,98,1,101,{gap:1});
  see(12,98,1,101.55,{gap:1});
  assert.equal(r.pos.qty,14*65,'a fifteenth lot would leave the buy fee unfunded');
  assert.ok(p.pos.qty>r.pos.qty);
  for(const x of [r,p]){
    const {qty,entry,buyFee}=x.pos;
    assert.ok(qty*entry+buyFee<=x.cash);
    assert.ok((qty+65)*entry+fee(qty+65,entry,true)>x.cash);
  }
}
{
  const {see}=rig();
  const [r,p]=see(0,85,1,99,{rawOnly:true});
  assert.ok(r.arm);
  assert.equal(p.arm,null,'weighted account must not fall back to raw rankings');
  assert.match(p.why,/weighted rankings/);
}
{
  // Expiry-day cutoffs apply identically regardless of ranking.
  const {see}=rig();
  const end=(14*60+45-(10*60+20))*60;
  const [r,p]=see(end,85,1);
  assert.equal(r.arm,null);
  assert.equal(p.arm,null);
  assert.equal(r.why,'Expiry entry window ended');
  assert.equal(p.why,r.why);
}
{
  const {see,raw,weighted}=rig();
  const [r,p]=see(0,66,.5);
  assert.ok(r.arm&&p.arm);
  // Five weaker raw values with high coverage displace only the weighted signal.
  for(let i=1;i<=5;i++)see(i,54+i,1);
  assert.equal(r.arm.signal,base);
  assert.notEqual(p.arm?.signal,base);
  assert.ok(weighted.events().some(e=>e.kind==='skipped'&&e.reason==='Signal left the top five'));
  assert.ok(!raw.events().some(e=>e.reason==='Signal left the top five'));
}
{
  const {see,raw,weighted}=rig();
  const [r,p]=see(0,85,1);
  see(1,85,1,102);
  see(2,85,1,104);
  assert.deepEqual(r.pos,p.pos,'matching decisions must get identical independent whole-account fills');
  assert.notEqual(r.pos,p.pos);
  const prior=clone(r);delete prior.ranking;delete prior.pos.points;
  const a=clone(p);
  raw.reset(day,prior,prior.at);
  weighted.reset(day,a,a.at);
  assert.equal(raw.snapshot().ranking,'raw');
  assert.equal(raw.snapshot().pos.qty,910);
  assert.equal(weighted.snapshot().pos.qty,910);
  assert.match(weighted.snapshot().warning,/restarted/);
  raw.reset(day,clone(p),p.at);
  weighted.reset(day,clone(r),r.at);
  assert.ok(raw.snapshot().disabled&&weighted.snapshot().disabled);
  const wrong=clone(p);wrong.ranking='raw';
  weighted.reset(day,wrong,p.at);
  assert.ok(weighted.snapshot().disabled);
  const malformed=clone(p);malformed.pos.points=-1;
  weighted.reset(day,malformed,p.at);
  assert.ok(weighted.snapshot().disabled);
  for(const change of [
    v=>v.signals++,v=>v.pos.trigger=v.pos.confirmation-16,
    v=>v.pos.buyQuote=v.pos.confirmation+.00001,v=>v.pos.buyDepth=String(v.pos.buyDepth),
    v=>v.pos.confirmation=v.pos.t_in-6
  ]){
    const broken=clone(p);change(broken);weighted.reset(day,broken,p.at);
    assert.ok(weighted.snapshot().disabled,'restart may not resurrect impossible receipts or signal totals');
  }
}
{
  const {see}=rig();
  const [r,p]=see(0,85,1,99,{staleRow:true});
  assert.ok(!r.arm&&!p.arm,'stale score cannot arm even if outer ranking clock is current');
  assert.match(r.why,/current score/);
  see(1,10,.3);assert.match(r.why,/new top-five/);
}
{
  const original=w.ApexResearch.shadowQuote;
  let calls=0;
  w.ApexResearch.shadowQuote=(...args)=>{calls++;return original(...args);};
  const {see}=rig();
  const [r,p]=see(0,85,1);
  see(1,85,1,102);see(2,85,1,104);see(3,85,1,105);
  assert.equal(calls,4,'raw and weighted share the same query only within a publication');
  assert.notEqual(r.pos,p.pos);
  assert.equal(r.pos.net,p.pos.net);
  w.ApexResearch.shadowQuote=original;
}
{
  const {see}=rig();
  const [r,p]=see(0,85,1);
  see(1,85,1,102);
  see(2,85,1,104);
  see(3,85,1,80);
  assert.equal(r.pending.reason,'Net stop');
  assert.equal(p.pending.reason,'Net stop');
  see(4,85,1,81);
  assert.deepEqual(r.trades,p.trades);
  assert.ok(r.cash<r.start);
  see(5,85,1,81,{terminal:true});
  assert.ok(r.ended&&p.ended&&!r.pos&&!p.pos);
}
if(process.argv.includes('--cost')){
  const samples=[[],[]], {see,raw,weighted}=rig('CE',samples);
  see(0,85,1);see(1,85,1,102);see(2,85,1,104);
  const original=w.ApexResearch.shadowQuote;
  let calls=0;
  w.ApexResearch.shadowQuote=(...args)=>{calls++;return original(...args);};
  for(let i=0;i<15000;i++)see(3+i*.05,85,1,104);
  assert.equal(calls,22500);
  assert.deepEqual(raw.snapshot().pos,weighted.snapshot().pos);
  assert.ok(Number.isFinite(raw.snapshot().pos.net));
  for(const [i,times] of samples.entries()){
    assert.equal(times.length,7000);times.sort((a,b)=>a-b);
    console.log(i?'Shared':'Separate',times.length,'calls · both books · p50/p95/p99/max us',
      ...[.5,.95,.99,1].map(q=>times[Math.ceil(times.length*q)-1].toFixed(2)));
  }
}
console.log('PASS S/R raw vs weighted · CE/PE divergence, independent cash, full-size bids/asks, costs, identical exits and restart isolation');
