'use strict';
// Generated publications only. Real premium account, pricing, quantity and costs.
// No feeds, disk journals, previous sessions, orders, web requests or engine.
const assert=require('node:assert/strict');
const {input,settings}=require('./premium232.cjs');
const {day,base}=require('./observer187.cjs');
global.window={evidenceObserver:true};
for(const name of ['insight-levels','insight-flows','insight-research','sr-history','sr-paper','sr-level-books','premium-lab','execution234'])
  require('../apex/static/'+name+'.js');
const api=window.ApexResearch, names=['srPaper','srPaperWeighted','srLevel','srAgree','srTrap',
  'labExpansion','labContinuation','labProtection'];
const money=x=>Math.round((x+Number.EPSILON)*100)/100;

// Opt-in inspection must leave every existing quote and all-in quantity
// identical. The worst level is the last consumed ask, not the last shown.
{
  const {s,packet}=input(1);
  s.heroes[0].aqty=260;
  packet.anchors.context.depth['25000|CE'].asks=[[100.25,260],[100.5,1000],[101,1000]];
  window.niftyBreadth=[packet];
  const leg={rr:'CE',strike:25000,key:'NIFTY|OPT|'+day+'|25000|CE',expiry:day};
  const plain=api.shadowQuote(s,leg,base,100000);
  const inspected=api.shadowQuote(s,leg,base,100000,true);
  assert.ok(!('worst' in plain));assert.equal(plain.qty,975);
  assert.deepEqual(inspected,{...plain,worst:100.5});
  const sale={...leg,qty:plain.qty};
  assert.deepEqual(api.shadowQuote(s,sale,base,0,true),api.shadowQuote(s,sale,base,0));
}

function fixture(rr='CE',{all=false}={}){
  const lab=window.ApexPremiumLab.create(settings);
  const sources=window.ApexPremiumLab.modes.map(k=>window.ApexSRPaper.createResearch(settings,lab.strategy(k)));
  const observer=window.ApexExecution234.create(settings);
  const events=[];
  lab.reset(day);sources.forEach(b=>b.reset(day));
  function send(i,price=100,f=.4*i,opts={}){
    const {s,packet}=input(i,{price,f,rr,qty:opts.qty??4000,age:opts.age??.1,extra:opts.extra||{}});
    s.champion='conductor';
    const t=s.published_s,h=s.heroes[0],d=packet.anchors.context.depth['25000|'+rr];
    if(opts.instrument!=null)h.id=opts.instrument;
    if(opts.asks){h.aqty=opts.asks[0][1];d.asks=opts.asks;}
    if(opts.depthAge!=null)d.stamp=t-opts.depthAge;
    if(opts.bids){h.bqty=h.depth_bqty=opts.bids[0][1];d.bids=opts.bids;}
    window.niftyBreadth=[packet];
    const current={side:rr,at:t,strike:25000,rows:['flow','stocks','structure'].map(id=>({
      id,value:id==='flow'?opts.flow??25:25,quality:1}))};
    const frame={current};
    lab.advance(s,frame,false);
    sources.forEach(b=>b.observe(s,null,false));
    const snap=structuredClone(sources[1].snapshot());
    opts.change?.(snap);
    const books=all?Object.fromEntries(names.map(k=>[k,snap])):
      {labContinuation:snap,labExpansion:sources[0].snapshot(),labProtection:sources[2].snapshot()};
    const before=JSON.stringify(books);
    if(opts.badFrame)current.side=rr==='CE'?'PE':'CE';
    const out=observer.step(s,frame,books,opts.terminal);
    assert.equal(JSON.stringify(books),before,'source books cannot be changed by the comparison');
    assert.deepEqual(observer.step(s,frame,books).events,[],'duplicate publication');
    for(const event of out.events)events.push({...event,at:t});
    return out;
  }
  for(let i=0;i<=180;i+=2)send(i);
  send(181,101);
  const open=send(182,102);
  assert.equal(open.active,all?8:3);
  assert.ok(open.events.every(e=>e.kind==='pair_open'&&e.entry===102.25&&e.qty===975&&e.cash===settings.start));
  return {send,events,get:k=>events.find(e=>e.kind===k&&e.book==='labContinuation')};
}
// A good price for another instrument must never validate a delayed purchase,
// a price cap or a control sale. The eight real source ledgers remain untouched.
for(const rr of ['CE','PE'])for(const atExit of [false,true]){
  const {send,events}=fixture(rr,{all:true});
  send(183,101,73);
  send(184,95,74,atExit?{}:{instrument:99});
  if(atExit){
    send(185,124,82);
    send(186,125,83,{bids:[[125,975],[124,65]],instrument:99});
  }else assert.ok(!events.some(e=>e.kind==='execution_fill'||e.kind==='limit_fill'));
  const outcomes=events.filter(e=>e.kind.endsWith('_pair'));
  assert.equal(outcomes.length,3*names.length);
  assert.ok(outcomes.every(e=>e.state==='unknown'&&e.delta===null&&/Instrument/.test(e.reason)));
}
function verify(e){
  assert.equal(e.state,'matched');
  for(const alt of [false,true]){
    const n=alt?e.altQty:e.qty,p=alt?e.altEntry:e.entry,q=alt?e.altExit:e.exit;
    const fee=money(api.fees(n,p*n,true,e.slice)),total=fee+api.fees(n,n*q,false,e.slice);
    assert.equal(fee,alt?e.altBuyFee:e.buyFee);
    assert.equal(money(total),alt?e.altFees:e.fees);
    assert.equal(money(n*(q-p)-total),alt?e.altNet:e.baseNet);
    assert.ok(n*p+fee<=e.cash&&n%e.lot===0);
  }
  assert.equal(e.delta,money(e.altNet-e.baseNet));
  assert.ok(e.altDecision<e.altBuyDepth&&e.altDecision<e.altBuyQuote&&e.altIn<e.altTrigger&&
    e.altTrigger<e.altSellQuote&&e.altTrigger<e.altSellDepth&&e.altOut<=e.t_out);
}
function divergence(rr,final,all=false){
  const {send,get,events}=fixture(rr,{all});
  send(183,105,76); // Exactly one second since control buy. Cannot fill yet.
  assert.ok(!get('execution_fill'));
  send(184,104,77); // First later full-size quote is worse. Take it.
  assert.equal(get('execution_fill').altEntry,104.25);
  send(185,115,89);
  send(186,109,80,{flow:-80});
  const signal=get('exit_signal');
  assert.equal(signal.pressure,-80);
  assert.ok(signal.floor>=signal.net&&signal.peak>signal.net);
  assert.ok(!get('exit_fill'),'no sale at trigger');
  send(186.5,112,81,{age:.6});
  assert.ok(!get('exit_fill'),'older receipt rejected even if published later');
  send(187,108,80);
  assert.equal(get('exit_fill').altExit,108);
  send(188,final,74);
  assert.ok(!get('exit_pair'),'source has not closed yet');
  send(189,final,73);
  const ex=get('exit_pair'),delay=get('execution_pair');
  verify(ex);verify(delay);
  assert.equal(ex.altQty,ex.qty);
  assert.equal(ex.altEntry,ex.entry);
  assert.equal(ex.altIn,ex.t_in);
  assert.equal(delay.altTrigger,delay.sellTrigger);
  assert.equal(delay.altOut,delay.t_out);
  assert.ok(delay.delta<0,'late purchase paid more');
  assert.equal(events.filter(e=>e.kind==='exit_pair').length,all?8:3);
  for(const e of events.filter(e=>e.kind==='exit_pair'||e.kind==='execution_pair'))verify(e);
  assert.equal(get('limit_pair').state,'missed');
  assert.equal(get('limit_pair').baseNet,ex.baseNet);
  assert.equal(get('limit_pair').delta,null);
  return {exit:ex,delay};
}
const faded=divergence('CE',90,true),ran=divergence('CE',126),put=divergence('PE',90);
assert.ok(faded.exit.altNet>0&&faded.exit.baseNet<0&&ran.exit.delta<0);
assert.equal(faded.exit.altNet,ran.exit.altNet,'future paths cannot change earlier proceeds');
assert.equal(put.exit.altNet,faded.exit.altNet,'PE sign mirrored');
{
  const {send,get}=fixture();
  send(183,101,73);send(184,95,74);
  const d=get('execution_fill');
  assert.equal(d.altEntry,95.25);assert.equal(d.altQty,1040,'all affordable lots recalculated');
  send(185,124,82);send(186,125,83,{bids:[[125,975],[124,65]]});
  const e=get('execution_pair');
  verify(e);verify(get('exit_pair'));
  verify(get('limit_pair'));assert.equal(get('limit_pair').altQty,1040);
  assert.equal(e.exit,125);assert.equal(e.altExit,(125*975+124*65)/1040);
  assert.equal(get('exit_pair').delta,0);
  assert.ok(e.delta>0);
}
{
  const {send,get}=fixture();
  send(183,101,73);send(184,95,74);send(185,124,82);send(186,125,83,{qty:975});
  const e=get('execution_pair');
  assert.equal(e.state,'unknown');assert.equal(e.delta,null,'cannot sell extra lots into invisible bids');
  assert.equal(get('limit_pair').state,'unknown');
}
{
  const {send,get}=fixture();
  send(183,101,73);send(184,100,75,{asks:[[100.25,910],[103,4000]]});
  const e=get('execution_fill');
  assert.ok(e.altEntry<get('pair_open').cap,'weighted ask clears the cap');
  assert.ok(!get('limit_fill'),'a single execution level exceeds the cap');
  send(185,101,76,{asks:[[101.25,260],[102,4000]]});
  const l=get('limit_fill');
  assert.equal(l.worst,102);assert.equal(l.cap,102.125);assert.ok(l.altEntry<l.worst);
  send(186,126,78);send(187,126,79);
  verify(get('execution_pair'));verify(get('limit_pair'));
  assert.notEqual(get('execution_pair').altIn,get('limit_pair').altIn);
}
{
  const {send,get}=fixture();
  send(183,103,74);send(184,96,75,{asks:[[96.25,65]]});
  assert.ok(!get('execution_fill'),'one lot available is not a smaller all-in fill');
  send(185,96,76,{depthAge:2.2});
  assert.ok(!get('execution_fill'),'old depth cannot pass the delayed clock');
  send(186,103,77,{asks:[[103.25,260],[103.50,2600]]});
  const fill=get('execution_fill');assert.ok(fill.altEntry>103.25&&fill.walk>0);
  send(187,126,88);send(188,124,87);verify(get('execution_pair'));
}
{
  const {send,get}=fixture();
  send(183,126,90);send(184,126,91);
  assert.ok(get('execution_miss'));
  const miss=get('execution_pair');
  assert.equal(miss.state,'missed');assert.equal(miss.altNet,null);
  assert.ok(miss.baseNet>0,'missed winners must remain visible');
}
{
  const {send,get}=fixture();
  for(let i=183;i<=189;i++)send(i,104,75,{asks:[[104.25,65]]});
  send(190,105,77);send(191,90,67);send(192,90,67);
  assert.match(get('execution_miss').reason,/deadline/);
  assert.equal(get('execution_pair').state,'missed');assert.ok(!get('execution_fill'));
}
{
  const {send,get}=fixture();
  send(183,115,95,{extra:{fut_trade_stamp_s:base+181.9}});
  send(184,108,75);
  assert.ok(!get('exit_signal'),'pre-entry futures cannot set a favourable peak');
}
{
  const {send,get}=fixture();
  send(183,111,78);send(184,108,77);
  send(185,125,83);send(186,123,84);
  assert.equal(get('limit_pair').state,'missed');
  assert.ok(get('limit_pair').baseNet>0);
  assert.equal(get('limit_pair').altNet,null);
}
{
  const {send,get}=fixture();send(183,114,83);send(184,105,75,{flow:-100});
  assert.ok(get('exit_signal'));
  send(185,106,76,{qty:65});
  assert.ok(!get('exit_fill'),'one lot cannot close a fifteen-lot trade');
  send(186,98,76);
  assert.equal(get('exit_fill').altExit,98,'take first full bid even after adverse slippage');
  send(187,90,72);send(188,89,71);
  const e=get('exit_pair');verify(e);
  assert.ok(e.altNet<0&&e.delta>0,'a protective trigger is not a guaranteed profit');
}
{
  const {send,get}=fixture();
  send(183,104,78);send(184,100,77,{extra:{pos_pending:{}}});
  send(185,99,78);send(186,126,85);send(187,125,84);
  assert.equal(get('limit_pair').state,'missed');
  assert.equal(get('execution_pair').state,'missed');
  assert.match(get('execution_pair').reason,/priority/);
}
for(const extra of [{reconnects:1},{blackout:{on:true}},{lot_size:30},{slice_limit:1200},{w0:'2027-01-05'}]){
  const {send,get}=fixture();send(184,100,75,{extra});
  assert.equal(get('execution_pair').state,'unknown');assert.equal(get('exit_pair').state,'unknown');
  assert.equal(get('exit_pair').delta,null);assert.ok(!get('execution_fill'));
}
{
  const {send,get}=fixture();send(183,115,89);send(184,108,79,{flow:-100,badFrame:true});
  assert.equal(get('exit_signal').pressure,null,'other side cannot tighten protection');
  send(185,106,75,{terminal:true});
  assert.ok(!get('exit_fill'));assert.equal(get('exit_pair').state,'unknown');
}
{
  const {send,get}=fixture();
  send(183,115,89);
  send(184,108,79,{extra:{fut_trade_age_s:7}});
  send(185,105,77);send(186,90,73);send(187,90,73);
  assert.equal(get('exit_pair').state,'unknown','no adaptive floor across an interrupted path');
  assert.equal(get('exit_pair').delta,null);
  verify(get('execution_pair')); // fresh option-only receipts remain independent
}
{
  const {send,get}=fixture();
  send(183,115,89);send(184,108,79);
  assert.ok(get('exit_signal'));
  send(185,105,77,{extra:{fut_trade_age_s:7}});
  send(186,90,73);send(187,90,73);
  assert.equal(get('exit_fill').altExit,105,'a decided sale needs only the later option receipt');
  verify(get('exit_pair'));
}
{
  const {send,get}=fixture();send(183,115,89);send(184,108,79,{extra:{fut_trade_age_s:7}});
  assert.ok(!get('exit_signal'),'stale futures cannot trigger a sale');
  send(185,104,75,{change:x=>x.pos.qty-=65});
  assert.equal(get('exit_pair').state,'unknown');
}
{
  const {send,get}=fixture();send(183,115,89);send(184,108,79);
  send(185,107,78);send(186,90,73);send(187,90,73,{change:x=>x.trades[0].net+=.01});
  assert.equal(get('exit_pair').state,'unknown');assert.equal(get('execution_pair').baseNet,null);
}
// Exercise the five actual S/R source accounts too. Controlled support
// observations are independent of the premium fixtures above.
for(const family of ['rank','level','trap']){
  const obs=window.ApexExecution234.create(settings);
  const controls=family==='rank'?[['srPaper','raw'],['srPaperWeighted','weighted']]:
    family==='level'?[['srLevel','level'],['srAgree','agree']]:[['srTrap','trap']];
  const books=Object.fromEntries(controls.map(([k,mode])=>[k,family==='rank'?
    window.ApexSRPaper.create({...settings,ranking:mode}):window.ApexSRLevelBooks.create({...settings,mode})]));
  const hist=window.ApexSRHistory.create(),events=[];
  for(const b of Object.values(books))b.reset(day);
  function see(i,f,price,value=80){
    const {s,packet}=input(i,{f,price});window.niftyBreadth=[packet];
    const t=s.published_s,accounts={};
    hist.observe(s,{side:'CE',at:t,rows:[null,null,null,null,{id:'structure',budget:15,value,quality:.5,points:value*.075}]});
    const ranks=family==='rank'?hist.snapshot():{day,expiry:day,last:t,rows:[
      {at:t,fut:s.fut_ltp,quality:.8,value,support:{level:25000,strength:70}}]};
    for(const [k,b] of Object.entries(books)){b.observe(s,ranks,false);accounts[k]=b.snapshot();}
    events.push(...obs.step(s,null,accounts).events);
  }
  if(family==='rank'){
    for(let i=0;i<5;i++)see(-6+i,i,99,65-i);
    see(0,5,99);see(1,6,100);see(2,7,101);
  }else if(family==='level'){see(0,10,100);see(1,2,100);see(2,2.5,101);}
  else{see(-1,5,100);see(0,-7,100);see(1,1,100);see(2,2,101);}
  assert.equal(events.filter(e=>e.kind==='pair_open').length,controls.length,family);
  see(3,8,102);see(4,9,100);see(5,12,125);see(6,13,124);
  for(const [k] of controls)for(const kind of ['exit_pair','execution_pair','limit_pair'])
    verify(events.find(e=>e.book===k&&e.kind===kind));
}
console.log('PASS generated CE/PE, all 8 accounts, underlying fade, future invariance, spread cap, depth, all-in cash, clock, fees, lost winners, stale data, expiry and interruption');
console.log(JSON.stringify({generatedOnly:true,protectFade:faded.exit.delta,protectRunner:ran.exit.delta,delayFade:faded.delay.delta,delayRunner:ran.delay.delta}));
if(process.argv.includes('--cost')){
  // Time the new step only, including its own real quote calls. The eight
  // bindings have identical data in this microbenchmark so request sharing
  // can be counted. Tests above use the eight actual sources independently.
  let calls=0;
  window.ApexResearch={...api,shadowQuote(...args){calls++;return api.shadowQuote(...args);}};
  const o=window.ApexExecution234.create(settings),empty=window.ApexExecution234.create(settings);
  const control=window.ApexSRLevelBooks.create({...settings,mode:'level'});
  control.reset(day);
  const idle=[],held=[],pricing=[];
  const stats=a=>{
    a.sort((x,y)=>x-y);
    const p=n=>+a[Math.floor((a.length-1)*n)].toFixed(2);
    return {n:a.length,median:p(.5),p95:p(.95),p99:p(.99),max:p(1)};
  };
  for(let i=0;i<3002;i++){
    const {s,packet}=input(i*.1,{age:.04,f:!i?10:i<3?2:4,price:i>=3?101:100});
    packet.made=packet.anchors.made=s.published_s-.02;
    for(let j=1;j<150;j++)s.heroes.push({...s.heroes[0],id:j+2,strike:25000+j*50});
    window.niftyBreadth=[packet];
    const t=s.published_s;
    control.observe(s,{day,expiry:day,last:t,rows:[{at:t,fut:s.fut_ltp,quality:.8,
      value:50,support:{level:25000,strength:70}}]},false);
    const snapshot=control.snapshot(),accounts=Object.fromEntries(names.map(k=>[k,snapshot]));
    let now=process.hrtime.bigint();
    const blank=empty.step(s,null,{});
    idle.push(Number(process.hrtime.bigint()-now)/1000);
    assert.equal(blank.active,0);
    calls=0;now=process.hrtime.bigint();
    const result=o.step(s,null,accounts);
    const us=Number(process.hrtime.bigint()-now)/1000;
    if(i>=2){
      assert.equal(result.active,8);
      assert.ok(calls<=1,'identical all-in requests must share one controlled query');
      (calls?pricing:held).push(us);
    }
  }
  window.ApexResearch=api;
  assert.equal(pricing.length,2,'one receipt and one initial comparison query despite expensive asks');
  assert.ok(held.length>2800);
  console.log(JSON.stringify({options:150,units:'microseconds',idle:stats(idle),
    eightIdenticalHolds:stats(held),eightIdenticalQuotes:stats(pricing)}));
}
