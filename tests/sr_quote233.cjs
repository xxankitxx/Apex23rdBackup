'use strict';
// Hand-built inputs. Test the shared price resolver, not mocked executions.
const assert=require('node:assert/strict');
global.window={evidenceObserver:true};
for(const f of ['insight-flows','insight-levels','insight-research','sr-paper'])
  require('../apex/static/'+f+'.js');
const day='2026-12-30', w0='2026-12-31', t=Date.parse(day+'T10:00:00+05:30')/1000;
const leg={key:'NIFTY|OPT|'+w0+'|25000|CE',expiry:w0,strike:25000,rr:'CE'};
const hero={strike:25000,rr:'CE',id:2,bid:99,ask:100,bqty:2000,aqty:2000,age_s:.1,
  depth_age_s:.1,depth_bid:99,depth_bqty:2000};
const s={mode:'live',phase:'CTS',feed:'LIVE',now:day+' 10:00:00',published_s:t,
  heroes:[hero],w0,atm:25000,reconnects:0,lot_size:65,slice_limit:1755};
function packet(age){
  const made=t-age+.05;
  const d={stamp:t-age,received:t-age,bids:[[99,2000]],asks:[[100,2000]]};
  return {made,day,anchors:{made,day,expiry:w0,generation:0,context:{depth:{'25000|CE':d}}}};
}
window.niftyBreadth=[packet(.1)];
const get=(p=leg,cash=100000,after=t-1,state=s)=>window.ApexSRPaper.quote(state,p,after,cash);
const ask=get();
assert.equal(ask.qty,975);
assert.equal(get({...leg}),ask);
assert.equal(get(leg,50000).qty,455,'cash is part of the sizing request');
assert.equal(get(leg,100000,t-.1).price,undefined,'same timestamp as trigger');
assert.equal(get({...leg,qty:65}).price,99);
assert.equal(get({...leg,qty:130}).qty,130);
assert.equal(get({...leg,qty:66}).price,undefined,'non-whole lots are rejected');
assert.equal(get({...leg,qty:2600}).price,undefined,'insufficient bids are not downsized');
for(const change of [{rr:'PE'},{expiry:'2027-01-07'},{key:'another contract'},{strike:25050}]){
  assert.equal(get().price,100);
  assert.equal(get({...leg,...change}).price,undefined);
}
assert.equal(get().price,100);
window.niftyBreadth=[packet(5)];assert.equal(get().price,undefined,'stale packet cannot use the old depth');
window.niftyBreadth=[packet(.1)];assert.equal(get().price,100);
assert.equal(get(leg,100000,t-1,{...s,heroes:[]}).price,undefined,'a replacement packet is a new evaluation');
s.published_s+=5;assert.equal(get().price,undefined,'a reused publisher object must not reuse an older result');
console.log('PASS publication-local quote isolation · quantity, fees, time, side, strike, expiry, stale packets');
