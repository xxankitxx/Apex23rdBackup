'use strict';
// Dashboard-only regression. No network, replay, clock, engine or browser.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const js = fs.readFileSync(path.join(__dirname, '../apex/static/app.js'), 'utf8');
function cut(start, stop) {
  const a = js.indexOf(start), b = js.indexOf(stop, a);
  assert(a >= 0 && b > a, start);
  return js.slice(a, b);
}
const section = [
  cut('const nil =', 'const clamp ='), cut('const prEsc =', '\n'),
  cut('const COUNCIL_WHY =', 'function councilEntry('),
  cut('const sinr =', 'const isStale ='), cut('const hm =', '\n'),
  cut('function prRace(', 'function prRaceBasis('),
  cut('const REF_BOOK =', '\n'), cut('const bookFull =', 'const buysUntil ='),
  cut('const SOLD_WHY =', 'function dayBest('),
  cut('let tradesSig = "";', 'function renderBookRows('),
  'return {renderTrades, ttPaint, ttScenario, ttOutcome, ttDay};'
].join('\n');
const table = {
  dataset: {}, tHead: {}, querySelector() { return this.body; },
  createCaption() { return this.caption = {}; }, deleteCaption() { this.caption = null; }
};
let emissions = 0, data;
table.body = { set innerHTML(s) { emissions++; data = s; } };
const elements = { tt: table, tstats: { dataset: {} } };
const document = {
  activeElement: null,
  createElement() {
    return {
      classList: { contains: n => n === 'tt-extra' },
      insertCell() { return this.cell = { appendChild(panel) { this.panel = panel; } }; }
    };
  }
};
const card = {};
const ui = new Function('$', 'window', 'document', section)(id => elements[id], { ApexLiveCard: card }, document);
const trade = {
  time_in: '10:19:12', time_out: '11:09:06', hold_s: 2994,
  trigger_t: Date.parse('2026-12-28T10:19:11+05:30') / 1000, fill_delay_s: 1.12, fill_slip: .4,
  exit_trigger_t: Date.parse('2026-12-28T11:09:04+05:30') / 1000,
  key: 'NIFTY|OPT|2026-12-29|25250|CE', strike: 25250, rr: 'CE', src: 'spot_orb45',
  lots: 10, qty: 650, entry: 100, exit: 101, pnl_rs: 650, pnl_pts: 1, peak_pts: 10,
  true_fill: true, fill_entry: 101, fill_exit: 100, fill_in: 'touch', fill_out: 'sweep',
  fill_in_why: 'quantity < order size', fees_rs: 100, net_rs: -750,
  reason: 'LOCK (detail <private>)', capital_after: 99250,
  conviction: { reach: { p: { '20': 23 }, status: 'first_passage_v3_guide' } }
};
const state = { now: '2026-12-28T11:10:13', book: { trades: 1, acct: { wins: 0, losses: 1, day_rs: -750 } }, trades: [trade] };
ui.renderTrades(state);
for (const label of [
  '10:19:12 → 11:09:06', 'Held 49m 54s', 'Expires 29 Dec', '10 lots, 650 units',
  '101.00 → 100.00', 'Net −1.1% · fees ₹100', 'signal 100.00 → 101.00', 'signal price +₹650',
  'Gross −₹650.00 · fees ₹100.00 · net −₹750.00', 'best-price estimate',
  'High 110.00 · Low —', 'Signal sale 9.00 pts below high', '₹5,850 off high at signal prices',
  'High 9.00 pts above buy', 'Sold 10.00 pts below high',
  'The rule showed a gain. The account lost ₹650.00 before fees.',
  'Bought 1.00 pts above the rule price. Sold 1.00 pts below the rule price.',
  'Effect on 650 units before fees · −₹1,300.00',
  'No scores saved in this browser', 'Buy 10:19:11 · delay 1.12 s', 'Sell 11:09:04',
  '+20% before stop · 23.0% guide', 'Profit lock', '&lt;private&gt;', 'quantity &lt; order size',
  'aria-controls="tt-breakdown-0" aria-expanded="false"', 'id="tt-breakdown-0" hidden'
]) assert(data.includes(label), label);
assert.doesNotMatch(data, /<private>|NaN|undefined/);
assert.match(table.tHead.hh, /Net result/);
assert.equal(table.dataset.net, 'true');
assert.equal(table.caption, undefined, 'do not present incomplete day totals');
ui.renderTrades(state);
assert.equal(emissions, 1, 'stable publications do not replace the ledger');
const loss = { ...trade, peak_pts: 0 };
card.tradeRange = t => t === trade ? {
  high: 54, low: -8, highAt: '10:30:01', lowAt: '10:21:33', from: '10:19:15',
  priceHigh: 111.3, priceLow: 94.1
} : null;
ui.renderTrades(state);
assert.match(data, /High 111\.30 · Low 94\.10/);
assert.match(data, /High \+54 at 10:30:01 · Low −8 at 10:21:33/);
assert.match(data, /Browser observations from 10:19:15 IST/);
trade.peak_pts = 12;
ui.renderTrades(state);
assert.match(data, /High 112\.00 · Low 94\.10/, 'engine peak supersedes an older local maximum');
trade.net_rs = null;
trade.conviction.reach.p['20'] = 110;
ui.renderTrades(state);
assert.match(data, /Net — · fees ₹100/);
assert.doesNotMatch(data, /110\.0% guide/);
assert.match(data, /No verified target estimate/);
card.tradeRange = () => { throw Error('unavailable'); };
trade.peak_pts = null;
ui.renderTrades(state);
assert.match(data, /High — · Low —/);
assert.match(data, /No scores saved in this browser/);
assert.doesNotMatch(data, /NaN|undefined|off high at signal prices/);
state.trades = [];
ui.renderTrades(state);
assert.match(data, /colspan="7".*Details unavailable/);

const win = { ...loss, time_in: '09:46:44', time_out: '09:48:44', hold_s: 120,
  entry: 100, exit: 102, fill_entry: 100, fill_exit: 102, peak_pts: 3,
  pnl_rs: 1300, net_rs: 1200, fill_in: 'sweep', fill_in_why: null };
const account = { reconciled: true, trades: 2, wins: 1, losses: 1, net_rs: 450, day_rs: 450, fees_rs: 200 };
const full = { trades: [loss, win], book: { trades: 2, acct: account } };
ui.renderTrades(full);
assert.match(data, /High 1\.00 pts below buy/, 'rule peak can be lower than the account purchase');
assert.match(data, /Sold 2\.00 pts above the buy price/);
for (const label of ['Won after fees', '+₹1,200.00', 'Lost after fees', '−₹750.00', 'Fees already deducted',
  '₹200.00', 'Average net per trade', '+₹225.00', '1 of 2 trades used a best-price estimate']) {
  assert(table.caption.innerHTML.includes(label), label);
}
account.reconciled = false;
ui.renderTrades(full);
assert.equal(table.caption, null, 'remove stale caption on account-only corrections');
account.reconciled = true;
for (const bad of [{ day_rs: 451 }, { fees_rs: 201 }, { wins: 2 }, { incomplete: 1 }, { adj_n: 1 }]) {
  assert.equal(ui.ttDay(full.trades, { trades: 2, acct: { ...account, ...bad } }), '');
}
assert.equal(ui.ttDay([loss], full.book), '');
assert.equal(ui.ttDay([loss, { ...win, fill_out: 'ltp' }], full.book), '');
assert.equal(ui.ttDay([loss, { ...win, fill_exit: 103 }], full.book), '');
assert.match(ui.ttOutcome(loss, { net: -20 }, 80, 100), /Fees of ₹100.00 exceeded the ₹80.00 gain/);
assert.match(ui.ttOutcome(loss, { net: -100 }, 0, 100), /same price/);
assert.match(ui.ttOutcome(loss, { net: -100, unpriced: true }, 0, 100), /quote was missing/);
assert.match(ui.ttOutcome(loss, { net: 900 }, 0, 100), /do not explain/);

// Clicking a native button expands the full width, preserves the original
// target across a new sale and only restores the selected trade.
function mockButton(trade) {
  const row = { after(next) { this.nextElementSibling = next; } };
  return {
    dataset: { trade }, nextElementSibling: { hidden: true },
    getAttribute(k) { return this[k]; }, setAttribute(k, v) { this[k] = v; },
    closest(s) { return s === 'tr' ? row : this; }, focus() { document.activeElement = this; }
  };
}
const live = {
  buttons: [], contains(b) { return this.buttons.includes(b); },
  addEventListener(type, fn) { assert.equal(type, 'click'); this.click = fn; },
  querySelectorAll(q) { return q.includes('aria-expanded') ? this.buttons.filter(b => b['aria-expanded'] === 'true') : this.buttons; },
  set innerHTML(ids) { this.buttons = ids.split(',').map(mockButton); }
};
ui.ttPaint(live, 'old');
const [old] = live.buttons;
old.focus();
live.click({target: old});
assert.equal(old.closest('tr').nextElementSibling.cell.colSpan, 7);
assert.equal(old.nextElementSibling.hidden, false);
ui.ttPaint(live, 'new,old');
const [latest, original] = live.buttons;
assert.equal(original['aria-expanded'], 'true');
assert.equal(document.activeElement, original);
assert.equal(latest.nextElementSibling.hidden, true);
live.click({target: original});
assert.equal(original['aria-expanded'], 'false');
assert.equal(original.closest('tr').nextElementSibling.hidden, true);
console.log('trade_history219 passed');
