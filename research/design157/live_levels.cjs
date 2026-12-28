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
// docs 183 E-02 (docs 184). Until 23 Dec a single stale futures look wiped the whole record, so the next
// fresh look read null. Now the stale look is an unobserved interval: RETENTION of each dated, completed
// test, INVALIDATION of everything that depends on continuity. Both are asserted, with the exact value.
{
  const after=zone(37,25050), f=after.reactions.FUT;
  // Retention: the 25030 hold of second 3 and the 25070 hold of second 5, with their own times.
  assert.deepEqual([f.support.level,f.support.count,f.support.known,f.resistance.level,f.resistance.count,f.resistance.known],
    [25030,1,36003,25070,1,36005]);
  // Zone half-width 2 (sigma15 4). Each hold travelled more than 6 widths after a 1 s delay; price is 20 away.
  const response=.35+.2/(1+1/45), strength=age=>Math.round(100*(.2+.25/3+response)*Math.exp(-age/900)/(1+20/12));
  const depth=age=>1-Math.pow(.5,Math.exp(-age/900));
  assert.equal(f.support.strength,strength(34));
  assert.equal(f.resistance.strength,strength(32));
  const bs=.3*depth(34), br=.3*depth(32);
  assert.ok(Math.abs(after.quality-(bs+br))<1e-12);
  assert.ok(Math.abs(after.value-(bs*strength(34)-br*strength(32))/(bs+br))<1e-12);
  assert.ok(Math.abs(after.value-(-0.023427884611674457))<1e-12);
  // Invalidation: the rolling comparison restarted (no 30 s change survives) and the gap is counted.
  assert.ok(!after.items.some(t=>t.includes("30s")));
  assert.equal(after.facts.record.gaps,1);
  assert.equal(after.facts.record.watch_s,0);
  assert.equal(after.facts.record.speed,null);
}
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
{
  // A seven-second gap. Was: the reading returned null. Now: every completed test stays with its level,
  // the rolling inputs restart, and the reading is the same levels seven seconds older.
  const before=zone(2499,25050), after=zone(2506,25050);
  assert.ok(before.value!==null && after.value!==null);
  for(const k of ["support","resistance"]) {
    const a=before.reactions.FUT[k], b=after.reactions.FUT[k];
    assert.deepEqual([b.id,b.level,b.count,b.failed,b.stalled,b.known,b.last],[a.id,a.level,a.count,a.failed,a.stalled,a.known,a.last]);
    assert.ok(b.depth<=a.depth && b.depth>a.depth-.01);   // seven seconds older, nothing added or dropped
  }
  assert.equal(after.facts.record.gaps,before.facts.record.gaps+1);
  assert.equal(after.facts.record.watch_s,0);
  // An open visit can never be settled by a price seen after a stale look or after a gap.
  for(const [stale,escape] of [[i=>zone(i,25050,{fut_age:6}),3],[()=>null,9]]) {
    levels.reset();
    zone(0,25050); zone(1,25050);
    assert.equal(zone(2,25031).value,null);        // the visit to 25030 opens here
    stale(3);
    assert.equal(zone(escape+1,25036).value,null); // the same escape that earned 44 above earns nothing
    assert.equal(zone(escape+1,25036).reactions.FUT.support,null);
  }
}
console.log("Side Watch and independent zone checks passed, including 2,500 synthetic observations in",
            Math.round(performance.now()-start), "ms");
