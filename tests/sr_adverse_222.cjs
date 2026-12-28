'use strict';
// No recorded data. Hand-built observations test the ranking, actual quote
// resolver and independent ledger together. No timers, app startup or network.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const w={};
for(const f of ['insight-flows','insight-levels','insight-research','sr-history','sr-paper'])
  new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/'+f+'.js'),'utf8'))(w);
const day='2026-12-28',expiry='2026-12-29',base=Date.parse(day+'T10:15:00+05:30')/1000;
const settings={start:100000,stop:10,target:20,hold:1800,entry:'09:25',zeroEnd:'14:45',zeroFlat:'15:00',flat:'15:40'};
const clone=x=>JSON.parse(JSON.stringify(x));
function scenario(right){
  const sign=right==='CE'?1:-1;
  const h=w.ApexSRHistory.create(), b=w.ApexSRPaper.create(settings);
  b.reset(day);
  function see(i,value,bid=99,{qty=2000,age=.1,terminal=false,expiryDay=expiry,atm=25000,gap=0,saleBlind=false,two=false}={}){
    const t=base+i,ask=bid+1;
    const d={stamp:t-age,received:t-age,bids:[[bid,qty]],asks:[[ask,qty]]};
    const src={day,expiry:expiryDay,generation:gap,made:t-.05,context:{depth:{['25000|'+right]:d}}};
    w.niftyBreadth=[{day,made:t-.05,anchors:src}];
    const hero={strike:25000,rr:right,id:2,bid,ask,bqty:qty,aqty:qty,age_s:age,
      depth_age_s:age,depth_bid:bid,depth_bqty:qty};
    const s={mode:'live',feed:'LIVE',phase:'CTS',now:new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' '),
      w0:expiryDay,health:{lag_s:0},heroes:saleBlind?[]:[hero],lot_size:65,slice_limit:1755,atm,
      fut_ltp:25000+sign*i,fut_age:.1,fut_trade_stamp_s:t-.1,fut_trade_age_s:.1,spot:24980,spot_range:{age:.1},
      published_s:t,reconnects:gap,book:{capital_exact:1},pos:{key:'unrelated',qty:1}};
    if(two)s.heroes.push({...hero,id:3,rr:right==='CE'?'PE':'CE'});
    const r={id:'structure',budget:15,value,quality:.5,points:15*.5*value/100};
    h.observe(s,{side:right,at:t,rows:[null,null,null,null,r]});
    b.observe(s,h.snapshot(),terminal);
    return b.snapshot();
  }
  // 28 Dec: only a reading that enters an established top five can arm. Five earlier scores stand first.
  for(let k=0;k<5;k++)see(-10+k,21+k);
  return {see,b};
}
function open(right){
  const {see,b}=scenario(right);
  assert.equal(see(0,20).pos,null);
  const trigger=see(1,32);
  assert.equal(trigger.arm.rr,right);
  assert.equal(trigger.arm.score,right==='CE'?32:-32);
  assert.equal(see(2,32,104,{age:1.1}).pending,null);
  assert.equal(see(3,32,103).pending.action,'buy');
  assert.equal(see(4,32,104,{age:1.1}).pos,null);
  assert.equal(see(5,32,104,{qty:65}).pos,null);
  const x=see(6,32,104,{atm:25050});
  assert.equal(x.pos.strike,25000);
  assert.equal(x.pos.entry,105);
  assert.equal(x.pos.qty,910);
  assert.equal(x.cash,100000);
  assert.equal(x.pos.trigger,base+1);
  assert.equal(x.pos.confirmation,base+3);
  assert.equal(x.pos.t_in,base+6);
  return {see,b};
}
for(const rr of ['CE','PE']){
  const {see,b}=open(rr);
  assert.equal(see(7,null,130).pending.action,'sell');
  assert.equal(see(8,null,132,{qty:65}).closed,0);
  const save=clone(b.snapshot());
  const invalid=clone(save);
  invalid.pos.buyFee+=.01;
  b.reset(day,invalid,invalid.at);
  assert.equal(b.snapshot().disabled,true,'corrupt buy fee must prevent startup');
  b.reset(day,save,save.at);
  assert.equal(see(9,null,80,{age:2.1}).closed,0,'pre-trigger quote cannot execute a sale');
  const x=see(10,null,80);
  assert.equal(x.closed,1);
  assert.equal(x.losses,1);
  assert.equal(x.trades[0].exit,80);
  assert.equal(x.trades[0].reason,'Net target');
  assert(x.trades[0].peak>0);
  const round=v=>Math.round(v*100)/100;
  const fees=(n,px,buy)=>1.18*(20*Math.ceil(n/1755)+n*px*.0003563)+n*px*(buy?.00003:.0015);
  const charge=round(fees(910,105,true))+fees(910,80,false);
  assert.equal(x.fees,round(charge));
  assert.equal(x.cash,round(100000+round(-25*910-charge)));
  assert.equal(see(10,null,150).closed,1);
}
{
  const {see}=open('CE');
  assert.equal(see(7,null,80).pending.action,'sell');
  const x=see(8,null,95,{terminal:true});
  assert.equal(x.closed,0);
  assert.equal(x.pending.action,'sell');
  assert.equal(x.pos.net,null);
  assert.equal(x.cash,100000);
}
{
  const {see}=scenario('PE');
  see(0,18);see(1,36);
  assert.equal(see(2,36,104,{gap:1}).pending,null);
  assert.equal(see(3,36,105,{gap:1}).pos,null);
}
{
  const {see}=scenario('CE');
  for(let k=0;k<5;k++)see(-5+k,-(6+k),99,{two:true});   // the other side's own five, so an opposite extreme can arm
  see(0,-5,99,{two:true});
  see(1,20);
  assert.equal(see(2,35).arm.rr,'CE');
  const x=see(3,-58,99,{two:true});
  assert.equal(x.arm.rr,'PE');
  assert.equal(x.arm.score,-58);
  assert.equal(x.pending,null);
  assert.equal(x.pos,null);
}
{
  const {see,b}=scenario('CE'),d={qty:100000};
  see(0,2,99,d);
  for(let j=0;j<12;j++){
    let i=j*5;
    see(i+1,30+j,99,d);
    see(i+2,30+j,103,d);
    see(i+3,30+j,104,d);
    see(i+4,30+j,130,d);
    const v=see(i+5,30+j,115,d);
    assert.equal(v.closed,j+1);
    b.logged();
  }
  const saved=clone(b.snapshot());
  assert.equal(saved.trades.length,10);
  assert.equal(saved.prior.wins,2);
  b.reset(day,clone(saved),saved.at);
  assert.equal(b.snapshot().cash,saved.cash);
  for(const field of ['cash','fees','wins']){
    const bad=clone(saved);
    bad[field]+=1;
    b.reset(day,bad,bad.at);
    assert.equal(b.snapshot().disabled,true,field+' after rotation must still reconcile');
  }
}
{
  const {see}=open('CE');
  assert.equal(see(7,32,118).pending,null);
  assert.equal(see(8,32,110).pending.reason,'Half of net peak returned');
  assert.equal(see(9,32,103).trades[0].net<0,true);
}
{
  const {see}=open('PE');
  assert.equal(see(1806,null,104,{saleBlind:true}).pending.reason,'Holding limit');
  assert.equal(see(1807,null,100).closed,1);
}
{
  const {see}=scenario('CE');
  see(0,18);see(1,35);
  for (const i of [5,9,13])see(i,35);
  const x=see(17,42);
  assert.equal(x.arm.score,42);
  assert.equal(x.pos,null);
}
{
  const {see}=scenario('CE');
  const e={expiryDay:day};
  for(let k=0;k<5;k++)see(-5+k,21+k,99,e);              // a new expiry starts its own ranks
  see(0,20,99,e);see(1,33,99,e);see(2,33,102,e);
  assert.ok(see(3,33,108,e).pos);
  assert.equal(see(17100,null,109,e).pending.reason,'Session flatten');
  assert.equal(see(17101,null,109,e).closed,1);
}
console.log('PASS · S/R signed extremes → full-size CE and PE orders, independent charges, stale exits, gaps and terminal risk');
