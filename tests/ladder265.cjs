// Synthetic observer snapshots only. Run with node tests/ladder265.cjs.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const window = {};
vm.runInNewContext(fs.readFileSync(require.resolve('../apex/static/insight-research.js'), 'utf8'), {window});
const research = window.ApexResearch;
const expiry = '2026-12-10', start = Date.parse('2026-12-08T09:15:00+05:30') / 1000;
const keys = Array.from({length: 10}, (_, i) => (25000 + 50 * i) + '|CE');
const book = (t, p) => ({
  stamp: t, received: t, volume: 100 + 2 * (t - start),
  bids: Array.from({length: 5}, (_, i) => [p - i * .05, 25, i]),
  asks: [[p + .05, 50, 2]]
});

// Use the same public API and separate histories with and without observer compaction.
const plain = research.create(), recorder = research.create();
function sample(dt, pendingKeys = []) {
  const t = start + dt, depth = {};
  if (!dt) {
    for (const key of keys) depth[key] = book(t, 107.05);
    depth[keys[1]].bids.pop();                 // Too thin even though verified.
    depth[keys[2]].asks[0][0] = 105;          // Crossed.
    depth[keys[3]].bids.at(-1)[1] = 0;       // Malformed last level.
    depth[keys[4]].asks[0].pop();             // Counts only matter to events.
    delete depth[keys[5]].asks;              // Bid-only sales are supported.
    depth[keys[6]].received -= .1;           // Before the trigger.
    depth[keys[7]].stamp -= 4;               // Stale.
    depth[keys[8]].stamp += 1;               // Future.
  } else {
    for (const key of keys.slice(0, 7)) depth[key] = book(t, 150.05);
    if (dt === 5) depth[keys[7]] = book(t, 170.05);
    if (dt > 5) depth[keys[8]] = book(t, 180.05);
  }
  const parallel = pendingKeys.map(key => ({active: true, book: key, accounting: {pending: {
    key: 'NIFTY|OPT|' + expiry + '|' + key, qty: 125, depth_buy: 90,
    t_in: start - 1, exit_trigger_t: start, t_out: t
  }}}));
  const state = {now: '2026-12-08 09:15:00', published_s: t, w0: expiry, atm: 25000,
    feed: 'LIVE', health: {lag_s: 0}, lot_size: 25, slice_limit: 50,
    fut_ltp: 25000 + dt / 8, fut_trade_age_s: 0, conductor: {parallel}};
  const current = {at: t, strike: 25000, side: 'CE', qty: 125,
    rows: Array.from({length: 6}, () => ({quality: 1, value: 10, budget: 10}))};
  const context = {depth, oiClock: 'field', oi: {[expiry]: {[keys[0]]: [1500 - dt, t]}},
    terms: {[expiry]: {[keys[0]]: [98 + dt / 20, 99 + dt / 20, t]}}};
  window.ApexLevels = {source: () => ({a: {made: t, expiry, context}})};
  window.evidenceObserver = false;
  window.observerInputs = null;
  const expected = plain.sample(state, {current});
  window.evidenceObserver = true;
  window.observerInputs = {state};
  research.bookEvents(context, new Map(), new Map(), t);
  const result = recorder.sample(state, {current});
  assert.deepStrictEqual(result, expected);
  assert(!result.paused);
  return result;
}

sample(0);
assert.equal(window.observerInputs.verifiedDepth.size, 4);
sample(1);
assert.equal(sample(5, [keys[8]]).ledger.length, 0);
for (let dt = 10; dt < 100; dt += 5) {
  const result = sample(dt);
  if (dt === 60) {
    assert.equal(result.writers[0].volume, 120);
    assert.equal(result.writers[0].checks, 4);
  }
}
const ledger = sample(100, keys.slice(0, 9)).ledger;
assert.deepStrictEqual(Array.from(ledger, x => x.price ?? x.reason), [
  106.95, 'First observed book too thin', 'First observed book invalid',
  'First observed book invalid', 106.95, 106.95, 149.95, 169.95,
  'No qualifying observation within 5s'
]);
assert.equal(sample(100.001, [keys[9]]).ledger.at(-1).reason, 'No qualifying observation within 5s');
console.log('Historical depth, delayed exits, clock boundaries and writer checks passed.');
