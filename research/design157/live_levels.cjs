/* Synthetic, self-contained checks. No engine, WebSocket, broker or tape. */
"use strict";
const assert = require("node:assert/strict");
global.window = {};
require("../../apex/static/insight-levels.js");
const levels = window.ApexLevels;
const state = () => ({
  now:"2026-12-21 09:36:01", published_s:1000, mode:"sim", w0:"2026-12-22", blackout:{on:false},
  fut_age:.4, fut_trade_age_s:.8, fut_ltp:25050, fut_hi:25070, fut_lo:25030, fut_prev:25000, domino:{sigma15:4}
});

function report() {
  function bar(t, px, bounce=false) {
    return {t, line:100, close:px, high:px, below:px<100, stayed_below:px<100, stayed_above:px>100, bounce};
  }
  const PE = {side:"PE",strike:25100,px:95,line:100,today:98,latest:bar("09:30",95),prior:bar("09:30",95),
              five:bar("09:35",95),one:bar("09:36",95)};
  const CE = {side:"CE",strike:24900,px:109,line:100,today:101,latest:bar("09:30",105),prior:bar("09:30",105),
              five:bar("09:35",108,true),one:bar("09:36",109)};
  return {ok:true,day:"2026-12-21",expiry:"2026-12-22",asof:"2026-12-18",made:999,t:"09:36",
    call:{strike:24900,want:24900,side:"CE"},put:{strike:25100,want:25100,side:"PE"},
    samples:{CE,PE,t:"09:36",near:[CE,PE],future:{mid:25010,today:25005}}};
}

function anchor(sw=report(), s=state(), side="CE") {
  return levels(s,side,{sideWatch:sw}).anchor;
}
const ce=anchor(), pe=anchor(report(),state(),"PE");
// The legacy pair remains available in the simulator only. A LIVE snapshot
// with no nine-chart input must not inherit its full-strength paired grade.
assert.equal(anchor(report(),{...state(),mode:'live',feed:'LIVE',atm:25000,reconnects:0}).value,null);
assert.equal(ce.value,100);
assert.equal(pe.value,-100);
assert.ok(!ce.pending && !pe.pending && ce.quality < 1);
assert.match(pe.reason,/against/);
assert.equal(ce.forStrike(24900).quality,ce.quality);
assert.equal(ce.forStrike(25000).quality,ce.quality*.6);
assert.ok(ce.forStrike(25000).pending);
assert.ok(ce.items.some(t=>t.startsWith("Futures")));
assert.ok(ce.items.some(t=>t.includes("1 OTM")));
const held=anchor(report(),{...state(),pos:{rr:"CE",strike:25000}});
assert.ok(held.pending);
assert.equal(held.quality,ce.forStrike(25000).quality);
assert.equal(held.forStrike(25000).quality,held.quality);
assert.match(held.reason,/Held/);
assert.equal(held.forStrike(24900).quality,ce.quality);
const old = {...report(),samples:null};
for (const sw of [null, old, {...report(),day:"2026-12-20"}, {...report(),expiry:"2026-12-23"},
    {...report(),t:"09:37"}, {...report(),made:1001}, {...report(),made:908},
    {...report(),asof:"2026-12-21"}, {...report(),ok:false}]) {
  const r = anchor(sw);
  assert.equal(r.value,null);
  assert.equal(r.quality,0);
  assert.ok(r.pending);
}
for (const variant of [{blackout:{on:true}}, {blackout:null}, {health:{lag_s:8}}, {now:"2026-12-21 15:30:00"},
  {now:"2026-12-21 09:37:31"}, {pos:{rr:"CE",expiry:"2026-12-29"}}]) {
  assert.equal(anchor(report(),{...state(),...variant}).value,null);
}
for (const mutate of [
  sw=>sw.samples.PE.latest.stayed_below=false, sw=>sw.samples.PE.latest.high=100,
  sw=>sw.samples.PE.prior.t="09:45", sw=>sw.samples.CE.five.bounce=false,
  sw=>sw.samples.CE.one.close=107, sw=>sw.samples.CE.one=null, sw=>sw.samples.PE.prior=null,
  sw=>sw.samples.CE.five.t="09:30"
]) {
  const sw = report();
  mutate(sw);
  const r = anchor(sw);
  assert.ok(r.pending);
  assert.ok(r.value<100);
  assert.ok(r.quality>0);
}
const sub=report(); sub.call.want=24850;
assert.ok(anchor(sub).pending && anchor(sub).quality < ce.quality);
const wrong=report(); wrong.samples.CE.strike=25000;
assert.equal(anchor(wrong).value,null);
const partial=report(); partial.samples.PE.one=null;
assert.ok(!anchor(partial).pending && anchor(partial).quality<ce.quality);

function zone(i, p, opts={}, side="CE") {
  const now = new Date(Date.UTC(2026,11,21,10,0,i)).toISOString().slice(0,19).replace("T"," ");
  return levels({...state(),now,fut_ltp:p,...opts},side).structure;
}
levels.reset();
assert.equal(zone(0,25050).value,null);
assert.equal(zone(1,25050).value,null);
assert.equal(zone(2,25031).value,null);
assert.equal(zone(3,25036).value,44);
assert.equal(zone(3,25036).quality,.15);
assert.ok(zone(4,25069).value>0);
const out=zone(5,25061), mirror=zone(5,25061,{},"PE");
assert.ok(out.value<0 && out.value === -mirror.value);
assert.ok(out.items.some(t=>t.startsWith("Support 25030")));
assert.ok(out.items.some(t=>t.startsWith("Resistance 25070")));
assert.deepEqual(out,zone(5,25061));
assert.deepEqual(out,zone(5,25061,{force:{verdict:"BROKE"},pressure:{}}));
for (let i=6;i<=35;i++) zone(i,25050);
assert.ok(zone(35,25050).items.some(t=>t.includes("30s")));
assert.equal(zone(36,25050,{fut_age:6}).value,null);
assert.equal(zone(37,25050).value,null);
assert.equal(zone(38,25050,{fut_age:null}).value,null);
assert.equal(zone(39,null).value,null);
assert.equal(zone(40,25050,{blackout:{on:true}}).value,null);
for(const age of [6,NaN,null,-1]) assert.equal(zone(41,25050,{fut_trade_age_s:age}).value,null);
levels.reset();
const start=performance.now();
for(let i=0;i<2500;i++) {
  const p=25050 + Math.sin(i * .05)*12;
  const r=zone(i,p);
  if (r.value!==null) assert.ok(Math.abs(r.value)<=100 && r.quality>0 && r.quality<=1);
}
assert.ok(zone(2499,25050).value!==null);
assert.equal(zone(2506,25050).value,null);
console.log("Side Watch and independent zone checks passed, including 2,500 synthetic observations in",
            Math.round(performance.now()-start), "ms");
