'use strict';
// Doc 256 §7. Generated quotes only. Every settlement uses a new full bid,
// including examples where that later price loses more than the floor.
const {fixture,position,settings,cost,money,open,day}=require('./accounts254.cjs');
const assert=require('node:assert/strict');
const cases={
  runner:[[100,0],[108,10],[116,20],[112,15],[110,12],[120,26],[130,40]],
  reversal:[[116.5,20],[110,12],[104,4],[97,-6],[91,-14]],
  flat:[[115,20],[112,20],[109,20],[105,20],[101,20],[97,20]],
  onePoint:[[115,20],[112,19],[109,19],[105,19]],
  breadth:[[116,20],[114,19],[112,17],[110,15],[107,12]],
  volatility:[[116,20],[117,12],[118,6],[117,0],[112,-6]],
  thin:[[114,10,{bids:[[114,500],[112,475]]}]],
  stale:[[116,20],[115,20,{extra:{fut_age:5}}],[114,17],[110,12],[104,5],[97,-3],[91,-12]],
  jump:[[116,20],[96,2],[95,0]],
};
function exercise(name,frequency=1,{gap=false,noFuture=false,vote=0,rr='CE'}={}){
  const {send,rows,x,closed}=fixture({rr}),pos=position(1);
  pos.rr=rr;pos.key=pos.key.slice(0,-2)+rr;
  send(1,{pos});send(2,{pos});
  const path=cases[name];
  for(let i=0;i<path.length;i++){
    const [price,move,opts]=path[i];
    for(let sub=0;sub<frequency;sub++){
      const o={pos,price,move,vote,...opts};
      if(name==='breadth'&&vote===-60){
        // Only the stocks reading is adverse. No corroborating votes.
        o.frame={score:0,rows:[{id:'stocks',quality:1,value:-60}]};
      }
      if(noFuture)o.extra={fut_trade_age_s:8,fut_trade_stamp_s:open+i-5};
      if(gap&&i===1&&!sub)o.gap=true;
      send(i+3+sub/frequency,o);
    }
  }
  // Explicit new publications finish the original source account. When
  // the path ends at a trigger the final quoted price is offered again.
  const [price,move,opts]=path.at(-1),end=path.length+3;
  send(end,{pos:{...pos,pending:true},price,move,...opts});
  const net=money(pos.qty*(price-pos.fill_entry)-pos.buy_fee-cost(pos.qty,price,false));
  const sale={...pos,t_out:open+end+1,exit_trigger_t:open+end,fill_out:'sweep',fill_exit:price,net_rs:net,
    fees_rs:money(pos.buy_fee+cost(pos.qty,price,false)),capital_after:money(100000+net)};
  send(end+1,{sale,price,move,...opts});
  send(end+2,{end:true});
  const batch=rows.filter(r=>r.book==='B');
  const [intent,buy,trigger,sell]=batch;
  assert.deepEqual(batch.map(r=>r.kind),['account_signal','account_buy','account_trigger','account_sell']);
  assert.ok(sell.at>trigger.at&&sell.depthAt>trigger.at&&sell.quoteAt>trigger.at&&buy.at>intent.at);
  assert.equal(buy.fee,67.63);assert.equal(buy.debit,97811.38);
  assert.equal(buy.qty,975);assert.equal(buy.friction,522.69);
  assert.equal(sell.qty,buy.qty);assert.equal(sell.net,money(sell.qty*sell.price-sell.fee-buy.debit));
  assert.ok(!x.books.B.invalid);
  return {name,day,settings,rows,x,lead:closed,trigger,sell};
}
const all=Object.fromEntries(Object.keys(cases).map(name=>[name,exercise(name,1,
  {vote:name==='breadth'?-60:0})]));
const held=['runner','thin'];
for(const [name,{trigger}] of Object.entries(all)){
  assert.equal(trigger.reason,held.includes(name)?'Source exit':'Protect profit',name);
  if(!held.includes(name))assert.equal(trigger.evidence.leg,name==='flat'?'premium':'retrace',name);
}
assert.ok(all.runner.sell.net>28000);
assert.equal(all.reversal.trigger.evidence.mark.price,104);
assert.equal(all.reversal.sell.price,97);
assert.ok(all.reversal.sell.net<0);
assert.equal(all.flat.trigger.evidence.mark.price,105);
assert.equal(all.flat.sell.price,101);
assert.equal(all.onePoint.trigger.evidence.mark.price,105);
assert.equal(all.breadth.trigger.evidence.pressure,.6);
assert.equal(all.breadth.trigger.at,exercise('breadth').trigger.at);
assert.equal(all.volatility.trigger.evidence.mark.price,112);
assert.equal(all.thin.sell.price,(500*114+475*112)/975);
assert.equal(all.stale.trigger.evidence.peakMark.price,116);
assert.equal(all.stale.trigger.evidence.best,20);
assert.equal(all.stale.trigger.evidence.mark.price,104);
assert.equal(all.jump.trigger.evidence.mark.price,96);
assert.equal(all.jump.sell.price,95);assert.ok(all.jump.sell.net<0);
// Both a missing futures stream and an actual publication break.
all.unavailable=exercise('flat',1,{noFuture:true});
assert.equal(all.unavailable.trigger.evidence.leg,'premium');
assert.equal(all.unavailable.trigger.evidence.peakMark.price,115);
all.interrupted=exercise('stale',1,{gap:true});
assert.equal(all.interrupted.trigger.evidence.peakMark.price,116);
assert.equal(all.interrupted.sell.interruptions,1);
all.fast=exercise('flat',5);
all.put=exercise('stale',1,{rr:'PE'});
assert.equal(all.put.trigger.evidence.move,all.stale.trigger.evidence.move);
assert.equal(all.put.trigger.evidence.current.price,24995);
for(const field of ['noise','floor','pressure','retrace','peak','net','leg'])
  assert.equal(all.fast.trigger.evidence[field],all.flat.trigger.evidence[field],field);
assert.equal(all.fast.trigger.at,all.flat.trigger.at);
// A damaged score packet on a holding never authorizes borrowing a
// different contract's evidence. The order stays live for fresh bids.
{
  const {send,x}=fixture(),pos=position(1);
  send(1,{pos});send(2,{pos});
  send(3,{pos,price:125,move:20});
  assert.deepEqual(send(3.5,{pos,price:124,move:19,badScore:true}),[]);
  assert.equal(x.books.B.malformed,1);assert.equal(x.books.A0.malformed,0);
  // A missing depth window is never converted into a sale or a zero.
  assert.deepEqual(send(4,{pos,price:98,move:0,qty:300}),[]);
  assert.equal(x.books.B.trades,0);assert.ok(x.books.B.holding);
  const trigger=send(5,{pos,price:100,move:2,frame:{rows:null}});
  assert.equal(trigger.find(r=>r.book==='B').evidence.peakMark.price,125);
}
if(process.argv.includes('--json'))console.log(JSON.stringify(all));
else console.log(JSON.stringify({scope:'Doc 256 generated cases only. No market data. End-of-path marks are offered afresh to close remaining positions.',
  command:'node tests/protect257.cjs',cases:Object.entries(all).map(([name,{trigger,sell}])=>({
  name,rule:trigger.evidence?.leg??trigger.reason,mark:trigger.evidence?.mark?.price??null,
  floor:trigger.evidence?.floor??null,noise:trigger.evidence?.noise??null,best:sell.peakNet,
  delaySeconds:+(sell.at-trigger.at).toFixed(3),exit:sell.price,net:sell.net}))},null,2));
