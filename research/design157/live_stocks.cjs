'use strict';
// Node-only fixtures. No engine, subscriptions, network, trade state or stored tapes.
const assert = require('node:assert/strict');
const vm = require('node:vm'), fs = require('node:fs'), path=require('node:path');
const api = {window:{}};
vm.runInNewContext(fs.readFileSync(path.resolve(__dirname,'../../apex/static/insight-stocks.js'),'utf8'),api);
const read=api.window.ApexStocks;
const start=1797828000;
const eq=(sym,wn,ltp,extra={})=>({sym,wn,ltp,age_s:0.1,wtag:'exact',group:'bank',chg:1,...extra});
const frame=(dt,rows,extra={})=>({published_s:start+dt, mode:'live', now:'2026-12-21 10:10:00', eq:rows,spot:25000,spot_range:{age:.2},...extra});
const A=(price=100,extra={})=>eq('A',10,price,extra);
const B=(price=100,extra={})=>eq('B',5,price,{group:'it',wtag:'estimate',...extra});
const match=(x,v)=>assert.ok(Math.abs(x-v)<1e-8,x+' vs '+v);
function none(r){
  assert.equal(r.value,null);
  assert.equal(r.quality,0);
  assert.ok(r.reason.length);
}
function warm(rows=[A(),B()],extra={}){
  read.reset();
  const r=read(frame(0,rows,extra),'CE');
  none(r);
  return r;
}

const first=warm();
assert.match(first.items.join('|'),/Since close \+15 bp/);
assert.match(first.items.join('|'),/Estimated weights · B/);
const packet=frame(60,[A(101),B(99),eq('OUTSIDE',0,10,{wb:20,wf:25})]);
const initial=JSON.stringify(packet);
const call=read(packet,'CE');
match(call.value,100/3);
match(call.quality,.09);
match(call.quality*call.value,3);
assert.match(call.items.join('|'),/1m \+5 bp \(≈ \+12.5 pts\) on 15% weight/);
assert.match(call.items.join('|'),/Sectors \(bp\) · bank \+10 · it -5/);
assert.doesNotMatch(call.items.join('|'),/OUTSIDE/);
const put=read(packet,'PE');
match(put.value,-call.value);
// docs/183 H-07: "leads" is kept for a shown time order. The largest
// supporter is called that. The old wording must be gone, not merely allowed.
assert.match(put.detail,/B is the largest support \(\+5 bp\)/);
assert.doesNotMatch(put.detail+call.detail,/leads|Leaders/);
assert.match(put.detail,/A is the largest drag/);
assert.match(put.items.join('|'),/Support \(bp\) · B \+5/);
assert.match(put.items.join('|'),/Against \(bp\) · A -10/);
assert.deepEqual(read(packet,'CE'),call);
assert.equal(JSON.stringify(packet),initial);
const partial=read(frame(60,[A(100.05),B(99,{age_s:10.1})]),'CE');
match(partial.value,50);
match(partial.quality,.06);
assert.match(partial.items.join('|'),/1 stale/);
assert.doesNotMatch(partial.items.join('|'),/Estimated weights/);
const unchanged=read(frame(60,[A(),B()]),'CE');
match(unchanged.value,0); match(unchanged.quality,.09);
assert.match(unchanged.items.join('|'),/Unchanged · A, B/);

for (const age_s of [-1,NaN,Infinity,null,undefined,10.001,'1']) {
  warm();
  none(read(frame(60,[A(101,{age_s})]),'CE'));
  warm([A(101,{age_s})]);
  none(read(frame(60,[A()]),'CE'));
}
for (const price of [0,NaN,Infinity,null,-2,'101']) {
  warm();
  none(read(frame(60,[A(price)]),'CE'));
}
for (const s of [null,{},frame(60,null),frame(60,[]),frame(60,[A()],{published_s:0}),frame(60,[A()],{blackout:{on:true}})]) {
  warm(); none(read(s,'CE'));
}
warm();
none(read(packet,'bad'));
for (const rows of [[A(101,{wn:101})], [A(101,{wn:0})], [A(101,{wn:NaN})], [A(101,{wtag:'n/a'})],
   [A(101,{wn:11})], [A(101,{wtag:'estimate'})], [A(101),A(102)], [A(101,{id:3}),B(102,{id:3})],
   Array.from({length:51},(_,i)=>eq('S'+i,1,100))]) {
  warm();
  none(read(frame(60,rows),'CE'));
}
warm();
assert.deepEqual(read(frame(60,[A(101),B(99),A(101),B(99)]),'CE'),call);
warm([A()],{spot_range:{age:100}});
assert.doesNotMatch(read(frame(60,[A(100.08)]),'CE').items.join('|'),/pts/);

// No reading can use information from after its reference time.
warm();
const causalEndpoint=read(frame(60,[A(100.1),B(101)]),'CE');
match(causalEndpoint.value,100);
warm();
read(frame(0.75,[A(119),B(120)]),'CE');
// The later quote must neither replace the exact endpoint nor erase it.
assert.deepEqual(read(frame(60,[A(100.1),B(101)]),'CE'),causalEndpoint);
read.reset();
read(frame(0.75,[A(119),B(120)]),'CE');
none(read(frame(60,[A(100.1),B(101)]),'CE'));
warm();
none(read(frame(70.01,[A()]),'CE')); // an endpoint may be ten seconds old by its own stamp (was two)
// The precise rule, both ends (docs/183 E-02). A price is usable while its own
// stamp is at most 10 s old: now, and at the moment the earlier end stands for.
warm();
const tenOld=read(frame(60,[A(101,{age_s:10})]),'CE');
match(tenOld.value,100);match(tenOld.quality,.06);
assert.match(tenOld.items.join('|'),/A price may be up to 10s old by its own stamp/);
warm();
none(read(frame(60,[A(101,{age_s:10.001})]),'CE'));
warm([A(100,{age_s:0})]);
match(read(frame(70,[A(101,{age_s:0})]),'CE').value,100);       // the earlier end is exactly 10 s before its target
warm([A(100,{age_s:0})]);
none(read(frame(70.001,[A(101,{age_s:0})]),'CE'));
warm([A(100,{age_s:.1})]);
none(read(frame(70,[A(101,{age_s:0})]),'CE'));                  // 10.1 s by its own stamp, whatever the publication time
// An interruption erases nothing but no main-feed quote pairs across it.
// Only a reset (new day, mode, expiry, backwards clock) empties the history.
warm();
read.interrupt();
none(read(frame(60,[A(101)]),'CE'));
match(read(frame(120,[A(102)]),'CE').quality,.06);              // numeric again at the first pair made after it
warm();
none(read(frame(60,[A()],{mode:'sim'}),'CE'));
warm();
none(read(frame(60,[A()],{now:'2026-12-22 10:10:00'}),'CE'));
warm();
read(frame(60,[A(101)]),'CE');
none(read(frame(59,[A(102)]),'CE'));
read.reset();
none(read(frame(119,[A(102)]),'CE'));
warm();
read(frame(60,[A(102)],{blackout:{on:true}}),'CE');
none(read(frame(61,[A(102)]),'CE'));

// Exercise ring wrap, expiry, direction, longer context and imperfect coverage.
read.reset();
let last;
for(let i=0;i<1820;i++){
  const rows=[A(100+i*.001),B(100-i*.001),eq('C',3,100+i*.001),eq('D',1,100-i*.001)];
  const state=frame(i,rows);
  const r=read(state,'CE');
  const opposite=read(state,'PE');
  if(i>=60){
    match(r.quality,.19*(i>=900?1:i>=300?.85:.60));
    match(r.value,-opposite.value);
    assert.ok(r.value>0 && r.value<=100);
  } else none(r);
  last=r;
}
assert.match(last.items.join('|'),/Top three account for/);
assert.match(last.items.join('|'),/Outside them, 0 support and 1 oppose/);
assert.match(last.items.join('|'),/5m \+.*15m \+/);
read.reset();
none(read(frame(1820,[A(110)]),'CE'));
// Partial coverage cannot spend the full 20-point budget on a unanimous move.
const weights=[10.38,9.05,7.58,5.10,4.20,3.79,3.37,3.35,2.93,2.52,2.52,2.52,2.20,1.85];
const basket=price=>weights.map((w,j)=>eq('S'+j,w,price,{wtag:j<10?'exact':'estimate'}));
warm(basket(100));
const tracked=read(frame(60,basket(100.2)),'CE');
match(tracked.value,100);
match(tracked.quality,0.6136*.60);
match(20*tracked.value*tracked.quality/100,7.3632);
assert.match(tracked.detail,/14\/50 stocks \(61.36% of Nifty weight\)/);
assert.match(tracked.items.join('|'),/Estimated weights · S10, S11, S12, S13/);
console.log('PASS · Nifty participation, missing data, unobserved weights, sign, timing, session changes and 3,640 bounded-window evaluations');
