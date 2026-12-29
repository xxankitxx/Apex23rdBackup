'use strict';
// Post-29-Dec paper settings, generated data only. No market files, orders or network.
const assert=require('node:assert/strict');
const {input,settings}=require('./premium232.cjs');
global.window={evidenceObserver:true};
for(const name of ['insight-levels','insight-flows','insight-research','sr-paper','premium-lab'])
  require('../apex/static/'+name+'.js');
const day='2026-12-30',expiry='2027-01-05';
const base=Date.parse(day+'T10:00:00+05:30')/1000;
const api=window.ApexResearch;
function fixture(rr='CE',start=base){
  let calls=0;
  window.ApexResearch={...api,shadowQuote(...args){calls++;return api.shadowQuote(...args);}};
  const lab=window.ApexPremiumLab.create(settings);
  const books=window.ApexPremiumLab.modes.map(k=>window.ApexSRPaper.createResearch(settings,lab.strategy(k)));
  lab.reset(day);books.forEach(b=>b.reset(day));
  function send(i,{fault=null,price=100,extra={},peer=i}={}){
    const {s,packet}=input(i,{rr,price,peer});
    const t=start+i, a=packet.anchors,h=s.heroes[0];
    Object.assign(s,{now:new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' '),
      published_s:t,fut_trade_stamp_s:t-.1,champion:'conductor',w0:expiry,entry_window:'09:25-15:30',...extra});
    Object.assign(packet,{day,made:t-.05});Object.assign(a,{day,expiry,made:t-.05});
    for(const q of Object.values(a.context.markets))q[1]=t-.1;
    for(const q of Object.values(a.context.depth))q.stamp=q.received=t-.1;
    if(fault==='expiry')h.expiry=day;
    if(fault==='duplicate')s.heroes.push({...h,strike:25050});
    if(fault==='stale')s.greek_age_s=null;
    if(fault==='key')h.key='NIFTY|OPT|'+expiry+'|24950|'+rr;
    if(fault==='future')a.context.markets['BANKNIFTY|FUT'][1]=t+1;
    window.niftyBreadth=[packet];
    const rows=['stocks','flow','structure'].map(id=>({id,value:25,quality:.8}));
    const f={current:{side:rr,at:t,strike:25000,rows}};
    calls=0;lab.advance(s,f,false);
    books.forEach(b=>b.observe(s,null,false));
    return books.map(b=>structuredClone(b.snapshot()));
  }
  return {send,lab,queries:()=>calls};
}
for(const rr of ['CE','PE']){
  const {send,lab,queries}=fixture(rr);
  for(let i=0;i<180;i+=2)send(i);
  send(180,{extra:{atm:null}});
  assert.equal(lab.snapshot().breaks,0,'missing ATM cannot claim an option break');
  assert.ok(send(181).every(a=>a.arm&&a.arm.rr===rr));
  assert.equal(queries(),2,'one full ask and one full bid for all three equal cash balances');
  assert.ok(send(182,{price:101}).every(a=>a.pending?.action==='buy'));
  assert.equal(queries(),1,'full bid shared only for matching quantity and signal clocks');
  assert.ok(send(183,{price:102}).every(a=>a.pos?.qty===975&&a.pos?.expiry===expiry));
  assert.equal(queries(),2,'independent account checks reuse only matching size and time');
}
for(const fault of ['expiry','duplicate','key','stale']){
  const {send,lab}=fixture();
  for(let i=0;i<180;i+=2)send(i,{fault});
  assert.ok(send(180).every(a=>a.skipped===1&&!a.arm),fault);
  assert.match(lab.snapshot().latest.econ.why,/same-contract/,fault);
}
{
  const {send}=fixture();
  for(let i=0;i<180;i+=2){send(i,{fault:'stale',peer:null});send(i+.3);}
  assert.ok(send(180.5).every(a=>a.arm),'coherent later snapshots can recover the missing first packet');
}
{
  const {send}=fixture();
  for(let i=0;i<180;i+=2)send(i,{fault:'future'});
  const books=send(180);
  assert.ok(books[0].arm&&books.slice(1).every(a=>a.skipped===1&&!a.arm));
}
{
  const {send}=fixture('CE',Date.parse(day+'T14:42:00+05:30')/1000);
  for(let i=0;i<180;i+=2)send(i);
  const books=send(180,{extra:{voice:null,conductor:{policy:'pair',buys_until:'99:99'}}});
  assert.ok(books.every(a=>a.skipped===1&&!a.arm&&a.why.includes('window')));
}
{
  // A younger 60s mark must not wait behind the original 180s mark. All
  // observations remain independent, even while a paper account is busy.
  const {send,lab}=fixture();
  for(let i=0;i<=180;i+=2)send(i);
  send(181,{extra:{fut_ltp:25070}});
  send(182,{extra:{fut_ltp:25075}});
  assert.equal(lab.snapshot().pendingMarks,4);
  for(let i=183;i<=363;i++)send(i,{extra:{fut_ltp:25076}});
  const marks=lab.events().filter(x=>x.kind==='mark');
  assert.deepEqual(marks.map(x=>[x.signal-base,x.horizon,x.at-base]),
    [[180,60,241],[182,60,243],[180,180,361],[182,180,363]]);
  assert.ok(marks.every(m=>Number.isFinite(m.net)));
  assert.equal(lab.snapshot().pendingMarks,0);
}
console.log('PASS 3 premium accounts · non-expiry CE/PE, contract integrity, clocks, partial packets and shared pricing');
