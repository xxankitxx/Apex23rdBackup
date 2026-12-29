'use strict';
// docs/183 C-02 / docs/184: account cash and the main page must tell ONE story.
// Drives the real render functions of apex/static/app.js in Node (no browser, no timers, no network) with constructed
// publications, and reads the visible text and the CSS class of every owner-facing surface that shows an account's
// trade result: closed receipt, spoken announcement, flat band, day headline, trade-log summary and rows, comparison
// bar, four-account card, and the held band.
//
//   node tests/ideas184_accounts.cjs                       constructed cases (the docs/183 worked example and others)
//   node tests/ideas184_accounts.cjs --cases FILE.json     also check rows produced by the real engine code
//                                                          (tests/test_ideas184_accounts.py writes that file)
//   node tests/ideas184_accounts.cjs --app OTHER/app.js    run against another copy of the page (e.g. the one before)
//   node tests/ideas184_accounts.cjs --show                print every surface for the worked example and stop
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
const appPath = arg('--app') || path.join(__dirname, '../apex/static/app.js');
const src = fs.readFileSync(appPath, 'utf8');

function page() {
  const section = (a, b) => { const i = src.indexOf(a), j = src.indexOf(b, i); assert(i >= 0 && j > i, 'section ' + a); return src.slice(i, j); };
  const els = {};
  function el(id) {
    return els[id] || (els[id] = { id, innerHTML: '', textContent: '', className: '', dataset: {}, style: {}, title: '', hidden: false,
      isConnected: true, clientWidth: 300, clientHeight: 100, offsetWidth: 1,
      classList: { _s: new Set(), toggle(c, v) { v ? this._s.add(c) : this._s.delete(c); }, add(c) { this._s.add(c); },
        remove(...c) { c.forEach(x => this._s.delete(x)); }, contains(c) { return this._s.has(c); } },
      querySelector(q) { return el(id + ' ' + q); }, querySelectorAll() { return []; },
      getContext() { return new Proxy({}, { get: () => () => ({ addColorStop() {} }), set: () => true }); },
      set hh(v) { this.innerHTML = v; }, get hh() { return this.innerHTML; },
      setAttribute() {}, getAttribute() { return null; }, appendChild() {}, addEventListener() {} });
  }
  const doc = { hidden: false, body: el('body'), getElementById: el, querySelector: () => null, querySelectorAll: () => [],
    addEventListener() {}, createElement: () => el('x' + Math.random()) };
  const clock = { ms: 1e12 };
  class FakeDate extends Date { static now() { return clock.ms; } }
  const has = (name) => src.includes(name);
  const code = [section('"use strict";', 'async function loadInstruments'), section('let liveHoldBase = null;', 'function render(s)'),
    section('const idOf =', 'function renderVerdict'), section('const SH =', 'function renderTape'),
    section('const REF_BOOK =', 'function refWhy('), section('const accountINR =', 'function renderRefused('),
    has('const PAIR_BOOKS') ? section('const PAIR_BOOKS', 'window.ApexTrade = ') : '',            // 25 Dec: names, stop levels, the sold line
    // the page before docs/184 judged an EXIT line on its points alone, inline in tapeSound()
    has('function exitCue(') ? section('function exitCue(', 'function tapeSound(')
      : 'function exitCue(x){const m=/= ([+-])([\\d.]+) pts/.exec(x);return m&&m[1]==="+"&&+m[2]>0?"win":"loss";}',
    'return {renderPos,renderTrades,renderBookRows,renderSummitLive,bandTemplate,bindBand,livePos,E,st,exitCue,',
    has('function renderDayPnl(') ? 'renderDayPnl,' : 'renderDayPnl(b){const d=$("daypnl");put(d,`${inr(b.pnl_rs)} today, ${sgn(b.pnl_pts)} points`);d.className=tone(b.pnl_rs);d.dataset.h="";},',
    'set(s){S=s},lot(v){LOT=v},prev(v){prevHad=v},px(id,v){last[id]=v}};'].join('\n');
  const names = ['document', 'window', 'performance', 'requestAnimationFrame', 'getComputedStyle', 'Date', 'setTimeout', 'clearTimeout',
    'setInterval', 'clearInterval', 'matchMedia', 'Element', 'localStorage', 'navigator', 'fetch'];
  const api = new Function(...names, code)(doc, { devicePixelRatio: 1, matchMedia: () => ({ matches: true }) }, { now: () => 1e9 }, () => 0,
    () => ({ getPropertyValue: () => '#123456' }), FakeDate, () => 1, () => {}, () => 1, () => {}, () => ({ matches: true }),
    function Element() {}, { getItem: () => null, setItem() {} }, {}, () => new Promise(() => {}));
  return { ...api, el, clock };
}

// the test's own money formatter (not the page's): ₹ with two decimals, Indian grouping, a real minus sign
const m2 = (x) => (x < 0 ? '−' : '') + '₹' + Math.abs(x).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const s2 = (x) => (x > 0 ? '+' : '') + m2(x);
const tip = x => Number.isFinite(x) ? ` title="${s2(x)}"` : '';      // 25 Dec: whole rupees in sight, the exact figure in the tooltip
const m0 = (x) => (x < 0 ? '−' : '') + '₹' + Math.round(Math.abs(x)).toLocaleString('en-IN');
const s0 = (x) => (x > 0 ? '+' : '') + m0(x);
const cls = (x) => x > 0 ? 'up' : x < 0 ? 'down' : '';
const WORD = { sweep: 'order book', touch: 'best price', ltp: 'no quote (signal price)' };

// Every surface for one publication: {book, trades:[newest first], row (the four-account row), variants}
function surfaces(pub) {
  const ui = page();
  const s = { pos: null, trades: pub.trades, book: pub.book, lot_size: 65, champion: pub.book.name, variants: pub.variants || [pub.book],
    conductor: { features: ['entry', 'plan', 'pressure'], parallel: [pub.row] } };
  ui.lot(65); ui.set(s); ui.prev(true);                    // the frame before held a position: this one is the close
  ui.renderPos(s, 0);
  const out = { announce: ui.el('posann').textContent, receipt: ui.el('pos').innerHTML };
  ui.clock.ms += 61000; ui.renderPos(s, 0);                // the receipt lasts 60 s, then the flat band
  out.flat = ui.el('pos').innerHTML;
  ui.renderDayPnl(s.book);
  const d = ui.el('daypnl');
  out.headline = d.dataset.h ? d.innerHTML : `<span class="${d.className}">${d.textContent}</span>`;
  ui.renderTrades(s);
  out.summary = ui.el('tstats').innerHTML; out.rows = ui.el('tt tbody').innerHTML.split('</tr>').filter(r => r.includes('<tr'));
  ui.renderBookRows(s); out.bar = ui.el('books').innerHTML;
  const host = {}; ui.renderSummitLive(host, s.conductor);
  out.card = host.hh.slice(host.hh.indexOf('summitPrimary'), host.hh.indexOf('</div></div>', host.hh.indexOf('summitPrimary')));
  out.cards = host.hh;
  return out;
}

// ── constructed publications ───────────────────────────────────────────────────────────────────────────────────────
// docs/183's worked example: 975 units; rule price 97 → 103 = +5,850.00; the account buys 650 @ 100 + 325 @ 100.50 and
// sells 650 @ 99 + 325 @ 98.50, pays 67.59 + 208.66 and ends 1,576.25 poorer at 98,423.75.
const QTY = 975, PAID = (650 * 100 + 325 * 100.5) / QTY, SOLD = (650 * 99 + 325 * 98.5) / QTY;
assert.equal(PAID * QTY, 97662.5); assert.equal(SOLD * QTY, 96362.5);
const NET = Math.round(((SOLD - PAID) * QTY - 276.25) * 100) / 100;
assert.equal(NET, -1576.25); assert.equal((103 - 97) * QTY, 5850); assert.equal(100000 + NET, 98423.75);

const trade = (over = {}) => ({ time_in: '10:00:00', time_out: '10:01:00', t_in: 101, trigger_t: 100, key: 'NIFTY|OPT|2026-12-29|25000|CE',
  adjustment: null, rr: 'CE', strike: 25000, lots: 15, qty: QTY, entry: 97, exit: 103, pnl_pts: 6, pnl_rs: 5850, reason: 'TEST exit',
  capital_after: 98423.75, hold_s: 59, ret_pct: 6.186, entry_bid: 99, entry_ask: 100, src: 'c20_9y', t_out: 160, exit_trigger_t: null,
  true_fill: true, fill_entry: PAID, fill_exit: SOLD, fill_in: 'sweep', fill_out: 'sweep', fees_rs: 276.25, net_rs: NET, unpriced: false,
  fill_in_why: null, fill_out_why: null, fill_in_age: null, ...over });
const acct = (over = {}) => ({ trades: 1, wins: 0, losses: 1, flat: 0, unknown: 0, net_rs: NET, ref_rs: 5850, fees_rs: 276.25,
  legs: { sweep: 2, touch: 0, ltp: 0 }, estimated: false, unpriced: 0, adj_n: 0, adj_rs: 0, legacy_n: 0, legacy_rs: 0,
  open_rs: 100000, close_rs: 98423.75, day_rs: NET, residual_rs: 0, reconciled: true, ...over });
// the legacy stats row exactly as Book.stats() gives it for this trade: a WIN of +5,850 on source points
const book = (over = {}) => ({ name: 'conductor', trades: 1, wins: 1, pnl_pts: 6, pnl_rs: 5850, capital: 98424, win_rate: 100, open: false,
  acct: acct(), ...over });
const row = (b, over = {}) => ({ book: 'conductor', active: true, holding: false, pending: false, trades: b.trades, true_fills: true,
  fills: b.acct ? b.acct.legs : null, gross: Math.round((b.capital_exact ?? b.capital) - 100000), capital_change: 0, basis: 'net_order_book',
  estimated: !!(b.acct && b.acct.estimated), open_fill_in: null, acct: b.acct || null, ...over });
const pub = (t, b, r) => ({ trades: [t], book: b, row: r || row(b, { gross: b.acct ? b.acct.day_rs : b.pnl_rs }) });

if (process.argv.includes('--show')) {                     // print what the owner would see for the worked example, then stop
  const o = surfaces(pub(trade(), book()));
  for (const k of ['announce', 'receipt', 'flat', 'headline', 'summary', 'rows', 'bar', 'card']) console.log(k.toUpperCase() + ': ' + String(o[k]).replace(/\s+/g, ' '));
  process.exit(0);
}
let checks = 0;
const test = (name, fn) => { try { fn(); checks++; } catch (e) { console.error('FAIL ' + name + '\n' + (e.stack || e)); process.exitCode = 1; } };
const none = (text, ...bad) => bad.forEach(b => assert(!text.includes(b), `"${b}" must not appear in: ${text}`));

test('worked example: every surface shows ONE LOSS of ₹1,576.25, and the rule price +₹5,850 beside it', () => {
  const o = surfaces(pub(trade(), book()));
  // closed receipt: the account's money leads, red; the rule price is labelled; no green figure anywhere
  assert.match(o.receipt, /<b class="rs down" title="−₹1,576\.25">−₹1,576<\/b>/);
  assert.match(o.receipt, /after charges · buy order book · sell order book<\/span>/);
  assert.match(o.receipt, /<span class="mist">signal price \+₹5,850 · \+6\.00 pts · before charges<\/span>/);
  assert.match(o.receipt, /₹97,663 paid/);
  none(o.receipt, 'rs up', 'deployed', 'estimated');
  assert.equal(o.announce, 'Sold 15 × 25000 CALL at 98.83. c20_9y. TEST exit. Account −₹1,576 after charges. Signal price +₹5,850 before charges.');
  // flat band: the count and the last result are the account's
  assert.match(o.flat, /1 trade today, 0 won · 1 lost after charges/);
  assert.match(o.flat, /Last: <b>c20_9y<\/b> · 25000 CALL · exit rule · −₹1,576 after charges at 10:01:00/);
  assert.match(o.flat, /₹98,424 ready/);
  none(o.flat, '1 won<', '+₹5,850');
  // day headline beside the capital
  assert.equal(o.headline, `<span class="down" title="After charges. By the signal prices, before charges: +₹5,850.">−₹1,576 today</span>`);   // 25 Dec: one figure, the rest in its tooltip
  assert.match(o.receipt, /^<div class="pb-receipt"><span class="lbl">SOLD<\/span><b class="sold-rs rs down">−₹1,576<\/b><span class="sold-line">25000 CALL · exit rule · 1 min · full-size prices<\/span><\/div>\s*<div class="sold-book">c20_9y<\/div>\s*<details class="sold-more">/);
  // trade log: summary, row colour, row figures
  assert.match(o.summary, /^<span class="tsum" title="Cash checked: opening cash and closes add up\. By the rules' prices, before charges: \+₹5,850\.">1 trade · 0 won · 1 lost · <span class="down" title="−₹1,576\.25">−₹1,576<\/span> after charges<\/span>$/);
  assert.equal(o.rows.length, 1);
  assert.match(o.rows[0], /<tr class="t r-TEST loss ce">/);
  // docs/194 panel 59 (25 Dec): the usual basis is no longer printed under every result; it is the tooltip. Another basis is still printed.
  assert.match(o.rows[0], /<td class="r rs down" title="−₹1,576\.25 · full-size prices">−₹1,576<\/td>/);
  assert.match(o.rows[0], /after charges · buy order book · sell order book<br>/);
  assert.match(o.rows[0], /signal price \+₹5,850 · \+6\.00 pts · \+6\.2% · before charges/);
  assert.match(o.rows[0], /15 lots, 975 units · ₹97,663 paid · 100\.17 → 98\.83/);
  assert.match(o.rows[0], /signal 97\.00 → 103\.00/);
  assert.match(o.rows[0], /Capital after ₹98,424/);
  none(o.rows[0], ' win ', 'rs up');
  // comparison bar and four-account card
  assert.match(o.bar, /<span class="v down">−₹1,576<\/span>/); assert.match(o.bar, / · after charges<\/span>/);
  assert.match(o.bar, /title="Signal prices ₹5,850 before charges"/);
  assert.match(o.card, /1 closed · 1 lost · 0 won/);   // 23 Dec: losers first on the account card (owner's rule)
  assert.match(o.card, /<strong class="down" title="-₹1,576\.25">-₹1,576<\/strong>/);
  assert.match(o.card, /Signal prices ₹5,850 before charges · cash reconciles/);
  assert.match(o.card, /Legs · 2 order book · 0 best price · 0 unpriced/);
  none(o.card, 'est.');
  assert.match(o.cards, /P&amp;L after charges at order-book prices, closed trades/);      // true here: both legs swept
  // one story: the account figure on every surface, the same sign, and nowhere "1 won"
  for (const [k, text] of Object.entries(o)) if (k !== 'rows' && k !== 'cards') {
    assert(/1,576/.test(text), k + ' shows the account figure');
    none(text, '1 won', 'class="up"', 'rs up', 'v up');
  }
});

test('a put mirrors the call: same account figures, same colours', () => {
  const o = surfaces(pub(trade({ rr: 'PE', key: 'NIFTY|OPT|2026-12-29|25000|PE' }), book()));
  assert.match(o.rows[0], /<tr class="t r-TEST loss pe">/);
  assert.match(o.receipt, /25000 PUT · 15 lots · 975 qty · ₹97,663 paid<\/span><b class="rs down" title="−₹1,576\.25">−₹1,576<\/b>/);
  assert.equal(o.announce, 'Sold 15 × 25000 PUT at 98.83. c20_9y. TEST exit. Account −₹1,576 after charges. Signal price +₹5,850 before charges.');
});

test('an older session / a source book row is drawn exactly as before (rule prices, no account wording)', () => {
  const t = trade({ capital_after: 105850 });
  for (const k of ['true_fill', 'fill_entry', 'fill_exit', 'fill_in', 'fill_out', 'fees_rs', 'net_rs', 'unpriced']) t[k] = null;   // the published row of a non-true-fill trade
  const b = book({ capital: 105850, acct: undefined }); delete b.acct;
  const o = surfaces(pub(t, b, row(b, { true_fills: false, basis: 'gross_source_prices', gross: 5850, acct: null, fills: null })));
  assert.match(o.receipt, /₹94,575 deployed<\/span><b class="rs up">\+₹5,850<\/b>\s+<span>\+6\.00 pts · \+6\.2%<\/span>/);
  assert.equal(o.announce, 'Sold 15 × 25000 CALL at 103.00. c20_9y. TEST exit. +₹5,850.');
  assert.match(o.flat, /1 trade today, 1 won<\/span>/); assert.match(o.flat, /Last: <b>c20_9y<\/b> · 25000 CALL · exit rule · \+₹5,850 at 10:01:00/);
  assert.equal(o.headline, '<span class="up">₹5,850 today, +6.00 points</span>');
  assert.equal(o.summary, '<span class="tsum">1 trade · 1 won · <span class="up">+₹5,850</span> · +6.00 pts</span>');
  assert.match(o.rows[0], /<tr class="t r-TEST win ce">/);
  assert.match(o.rows[0], /₹94,575 deployed · 97\.00 → 103\.00/);
  assert.match(o.rows[0], /<td class="r rs up">\+₹5,850<small>before charges<\/small><\/td>/);
  assert.match(o.bar, /<span class="n">Conductor \(pool account\)<\/span>/); assert.match(o.bar, /<span class="v up">₹5,850<\/span>/);
  assert.match(o.card, /1 closed\s+<strong class="up" title="₹5,850\.00">\+₹5,850<\/strong>/);
  assert.match(o.cards, /All-in · gross P&amp;L on closed trades/);
  for (const [k, text] of Object.entries(o)) if (k !== 'rows') none(String(text).replaceAll('Prices and charges', ''), 'after charges', 'signal price', 'estimated', 'cash ✓', 'lost');
});

test('buy fallback (top quote): the leg is named and the cash is marked estimated', () => {
  const t = trade({ fill_in: 'touch', fill_entry: 100, fill_in_why: 'the visible levels do not cover the affordable quantity', fill_in_age: 0.1 });
  const b = book({ acct: acct({ legs: { sweep: 1, touch: 1, ltp: 0 }, estimated: true }) });
  const o = surfaces(pub(t, b));
  assert.match(o.receipt, /after charges · buy best price · sell order book · <span class="chip warn" title="the visible levels do not cover the affordable quantity; buy packet age 0\.1 s, quote age unverified">estimated<\/span>/);
  assert.match(o.rows[0], /buy best price · sell order book · <span class="chip warn"[^>]*>estimated<\/span>/);
  assert.match(o.announce, /Account −₹1,576 after charges, estimated\./);
  assert.match(o.headline, /title="After charges, part of it at a best-price estimate\.[^"]*">−₹1,576 today<\/span>/);
  assert.match(o.summary, /title="1 leg at a best-price estimate\. /);
  assert.match(o.card, /<strong class="down" title="-₹1,576\.25">-₹1,576 · est\.<\/strong>/);
  assert.match(o.cards, /1 leg not through the order book \(see each card\)/);
  none(o.cards, 'at order-book prices');
});

test('sale fallback (top quote) and sale with no quote are named separately', () => {
  let o = surfaces(pub(trade({ fill_out: 'touch', fill_out_why: 'no order-book frame covers the whole quantity within the timing checks' }),
    book({ acct: acct({ legs: { sweep: 1, touch: 1, ltp: 0 }, estimated: true }) })));
  assert.match(o.receipt, /buy order book · sell best price · <span class="chip warn" title="no order-book frame covers the whole quantity within the timing checks">estimated<\/span>/);
  assert.match(o.rows[0], /buy order book · sell best price/);
  o = surfaces(pub(trade({ fill_out: 'ltp', unpriced: true, fill_out_why: 'no quote for the contract' }),
    book({ acct: acct({ legs: { sweep: 1, touch: 0, ltp: 1 }, estimated: true, unpriced: 1 }) })));
  assert.match(o.receipt, /buy order book · sell no quote \(signal price\) · <span class="chip warn" title="no quote for the contract">estimated<\/span>/);
  assert.match(o.card, /Legs · 1 order book · 0 best price · 1 unpriced/);
  assert.match(o.summary, /title="1 leg at a best-price estimate\. /);
});

test('an unpriced purchase is named too, and an unknown result stays "—" with no colour', () => {
  let o = surfaces(pub(trade({ fill_in: 'ltp', fill_entry: 97, unpriced: true, fill_in_why: 'no quote for the contract', fill_in_age: null }),
    book({ acct: acct({ legs: { sweep: 1, touch: 0, ltp: 1 }, estimated: true, unpriced: 1 }) })));
  assert.match(o.receipt, /buy no quote \(signal price\) · sell order book · <span class="chip warn"/);
  const unknown = acct({ wins: 0, losses: 0, unknown: 1, net_rs: null, day_rs: null, residual_rs: null, reconciled: null });
  o = surfaces(pub(trade({ net_rs: null }), book({ acct: unknown }), row(book({ acct: unknown }), { gross: -1576.25 })));
  assert.match(o.receipt, /<b class="rs ">—<\/b>/);
  assert.match(o.rows[0], /<tr class="t r-TEST  ce">/); assert.match(o.rows[0], /<td class="r rs " title="full-size prices">—<\/td>/);
  assert.match(o.headline, /^<span class="" title="After charges[^"]*">— today<\/span>$/);
  assert.match(o.summary, /0 won · 0 lost · <span class="">—<\/span> after charges · 1 unknown · cash not checked/);
  assert.match(o.flat, /Last: <b>c20_9y<\/b> · 25000 CALL · exit rule · — after charges/);
  assert.match(o.card, /cash check unknown/);
  assert.match(o.bar, / · signal prices · cash unknown<\/span>/);
});

test('a recovery adjustment is labelled, never counted as a win or a loss, and the cash bridge is shown', () => {
  const adj = trade({ adjustment: 'recovery', reason: 'RECOVERY source lost, fresh quote', net_rs: 900, pnl_rs: 12675, pnl_pts: 13, exit: 110, time_out: '10:05:00' });
  const a = acct({ adj_n: 1, adj_rs: 900, day_rs: NET + 900, close_rs: 100000 + NET + 900 });
  const b = book({ trades: 2, wins: 2, pnl_rs: 18525, pnl_pts: 19, capital: 99324, acct: a });
  const p = pub(adj, b); p.trades = [adj, trade()];
  const o = surfaces(p);
  assert.equal(o.rows.length, 2);
  assert.match(o.rows[0], /<tr class="t r-RECOVERY  ce">/);                       // neither win nor loss
  assert.match(o.rows[0], /<span class="chip">recovery adjustment<\/span>/);
  assert.match(o.rows[1], /<tr class="t r-TEST loss ce">/);
  assert.match(o.summary, /2 trades · 0 won · 1 lost · <span class="down" title="−₹676\.25">−₹676<\/span> after charges · 1 adjustment/);
  assert.match(o.flat, /2 trades today, 0 won · 1 lost after charges/);
  assert.match(o.card, /cash reconciles · 1 adjustment/);
  assert.match(o.receipt, /<span class="chip">recovery adjustment<\/span>/);
});

test('an account holding a position bought at the top quote says so on its card', () => {
  const b = book(), r = row(b, { gross: NET, holding: true, estimated: true, open_fill_in: 'touch', basis: 'net_estimated' });
  const o = surfaces(pub(trade(), b, r));
  assert.match(o.card, /<small class="down">Open position bought at the best offer · estimated<\/small>/);
  assert.match(o.card, /<strong class="down" title="-₹1,576\.25">-₹1,576<\/strong>/);            // the closed-trade cash itself was all order book
  none(surfaces(pub(trade(), b)).card, 'Open position bought');
});

test('cash that does not add up is said so', () => {
  const a = acct({ close_rs: 98673.75, residual_rs: 250, reconciled: false });
  const o = surfaces(pub(trade(), book({ capital: 98674, acct: a })));
  assert.match(o.summary, / · <span title="₹250\.00">cash off ₹250<\/span>/);
  assert.match(o.card, /cash off by ₹250\b/);
});

test('held position: the rule-price figure is labelled, the account line and the header use the price paid', () => {
  const ui = page();
  const p = { ...trade(), id: 7, last: 99, best_prem: 97, peak_pts: 0, expiry: '2026-12-29', dir: 1, buy_fee: 67.59, hold_s: 10 };
  for (const k of ['exit', 'fill_exit', 'fill_out', 'net_rs', 'fees_rs', 'unpriced', 'pnl_pts', 'pnl_rs', 'capital_after', 'time_out', 't_out']) delete p[k];
  const s = { pos: p, trades: [], book: { name: 'conductor', trades: 0, wins: 0, pnl_pts: 0, pnl_rs: 0, capital: 100000, capital_exact: 100000, win_rate: null, open: true }, lot_size: 65 };
  ui.lot(65); ui.set(s);
  const band = ui.bandTemplate(p, s.book);
  assert.match(band, /paper purchase <b>100\.17<\/b> \(buy order book\) · signal price <b>97\.00<\/b> vs mid 99\.50 · in at/);
  assert.match(band, /<small class="pb-basis">At the last price · the sale charge is still to come<\/small><small class="pb-basis" id="posacct"><\/small>/);
  assert.match(band, /Capital deployed<\/span><b>₹97,730<\/b>/);                 // 97,662.50 paid + 67.59 buy charge
  assert.match(band, /Cash left<\/span><b>₹2,270<\/b><small>0 more lots affordable/);
  ui.bindBand();
  ui.livePos(99, true);                                                           // last price 99: above the signal price, below the price paid
  assert.equal(ui.el('pospnl').textContent, '−₹1,205');                           // 25 Dec: the account's own money is the big figure
  assert.match(ui.el('pospts').textContent, /^−1\.24 a unit$/); assert.equal(ui.el('posret').textContent, '−1.2%');
  assert.equal(ui.el('posacct').innerHTML, 'Paid 100.17 · buy order book · by the signal price 97.00: <span class="up">+₹1,950</span>');   // docs/186 A1
  assert.equal(ui.el('cap').textContent, '₹98,795');                              // 100,000 − 1,205.09
  assert.equal(ui.el('daypnl').innerHTML, '<span class="down" title="Open trade −₹1,205 on the price paid · at last price · closed trades ₹0">−₹1,205 today</span>');
  assert.notEqual(ui.el('pbtag').textContent,'RULE GAIN ▲');
  ui.clock.ms+=3100;ui.livePos(99,true);                                           // the colour waits 3 s near break-even
  assert.equal(ui.el('pbtag').textContent,'IN LOSS ▼');                      // 23 Dec: the band follows the account's money, not the signal price
  for(const bad of [{buy_fee:null},{fill_entry:null},{buy_fee:-1},{fill_entry:0}]){
    const probe=page(),pos={...p,...bad};
    probe.lot(65);probe.set({...s,pos});probe.bindBand();probe.livePos(99,true);
    assert.equal(probe.el('cap').textContent,'—');assert.equal(probe.el('pospnl').textContent,'—');assert.notEqual(probe.el('pospnl').style.color,'#123456');
    assert.match(probe.el('daypnl').innerHTML,/Open result unavailable/);
    assert.match(probe.bandTemplate(pos,s.book),/Capital deployed<\/span><b>—<\/b>/);
  }
  // a weaker purchase says so
  const weak = { ...p, fill_in: 'touch', fill_entry: 100, fill_in_why: 'x' };
  assert.match(ui.bandTemplate(weak, s.book), /paper purchase <b>100\.00<\/b> \(buy best price · estimated\)/);
  // a source book's / older position: the band it always had
  const old = { ...p }; for (const k of ['true_fill', 'fill_entry', 'fill_in', 'buy_fee']) delete old[k];
  const legacy = ui.bandTemplate(old, s.book);
  assert.match(legacy, /paid <b>97\.00<\/b> vs mid 99\.50 \(<b>−2\.50<\/b> over mid, spread 1\.00\) · in at/);
  assert.match(legacy, /<small class="pb-basis">Last price · before costs<\/small>\s/);
  assert.match(legacy, /Capital deployed<\/span><b>₹94,575<\/b>/);
  assert(!legacy.includes('posacct') && !legacy.includes('paper purchase'));
  const ui2 = page(); ui2.lot(65); ui2.set({ ...s, pos: old }); ui2.bindBand(); ui2.E.posacct = null; ui2.livePos(99, true);
  assert.equal(ui2.el('cap').textContent, '₹1,01,950');
  assert.equal(ui2.el('daypnl').innerHTML, '<span class="up" title="Open trade +₹1,950 · closed trades ₹0">+₹1,950 today</span>');
});

test('held with earlier true-fill closes: "booked" is the account cash change, not the rule-price total', () => {
  const ui = page();
  const p = { ...trade(), id: 7, last: 99, expiry: '2026-12-29', dir: 1, buy_fee: 67.59, hold_s: 10 };
  for (const k of ['exit', 'fill_exit', 'fill_out', 'net_rs']) delete p[k];
  ui.lot(65); ui.set({ pos: p, trades: [trade()], book: book(), lot_size: 65 }); ui.bindBand(); ui.livePos(99, true);
  assert.match(ui.el('daypnl').innerHTML, /closed trades −₹1,576\.25 after charges">−₹2,781 today</);
});

test('the browser cue and the full-screen banner follow the account result, as the engine speaker does', () => {
  const ui = page();
  // the engine's EXIT line for the worked example (engine_main.conductor_exit_text): rule +6.00 pts, account −1,576.25
  const lost = 'CE 25000 15 lots · 97.00 → 103.00 = +6.00 pts / ₹+5,850 (rule price, before charges) · TEST exit · via c20_9y · account after charges ₹-1,576.25 (buy order book · sell order book) · capital ₹98,424';
  assert.equal(ui.exitCue(lost), 'loss');                                         // was "win": SOLD IN PROFIT on a losing account trade
  assert.equal(ui.exitCue(lost.replace('₹-1,576.25', '₹+1,576.25')), 'win');
  assert.equal(ui.exitCue('PE 25000 15 lots · 103.00 → 97.00 = -6.00 pts / ₹-5,850 (rule price, before charges) · STOP · via x · account after charges ₹+12.50 estimated (buy top quote · sell order book) · capital ₹1,00,013'), 'win');
  assert.equal(ui.exitCue(lost.replace('₹-1,576.25', '₹+0.00')), 'flat');
  assert.equal(ui.exitCue(lost.replace('₹-1,576.25','unknown')), 'unknown');
  const debit=surfaces(pub(trade({buy_fee:67.59}),book())).receipt;
  assert.match(debit,/₹68 buy charge · ₹97,730 debited/);
  // a source book's / older line has no account part: judged on its points, as before
  assert.equal(ui.exitCue('CE 25000 1 lots · 97.00 → 103.00 = +6.00 pts / ₹+390 · TEST exit · via c20_9y · capital ₹1,00,390'), 'win');
  assert.equal(ui.exitCue('CE 25000 1 lots · 103.00 → 97.00 = -6.00 pts / ₹-390 · STOP · capital ₹99,610'), 'loss');
  assert.equal(ui.exitCue('CE 25000 1 lots · 97.00 → 97.00 = +0.00 pts / ₹+0 · TIME · capital ₹1,00,000'), 'loss');
});

// ── rows produced by the real engine code (written by tests/test_ideas184_accounts.py) ─────────────────────────────
const file = arg('--cases');
if (file) {
  for (const c of JSON.parse(fs.readFileSync(file, 'utf8'))) test('engine row: ' + c.name, () => {
    const t = c.trades[0], a = c.book.acct, o = surfaces(c);
    if (c.event) assert.equal(page().exitCue(c.event), /· RECOVERY /.test(c.event) ? 'unknown' : !t.true_fill ? (t.pnl_pts > 0 ? 'win' : 'loss')
      : !Number.isFinite(t.net_rs) ? 'unknown' : t.net_rs > 0 ? 'win' : t.net_rs < 0 ? 'loss' : 'flat', c.event);   // docs/186 A8, A9
    if (!t.true_fill) {                                                           // legacy row: signal prices, as before
      assert(!a, 'no account aggregate for a book without true fills');
      assert(o.receipt.includes(`<b class="rs ${cls(t.pnl_rs)}">${s0(t.pnl_rs)}</b>`), o.receipt);
      assert(o.summary.includes(`${c.book.trades} trade${c.book.trades === 1 ? '' : 's'} · ${c.book.wins} won · <span class="${cls(c.book.pnl_rs)}">${s0(c.book.pnl_rs)}</span>`), o.summary);
      none(o.receipt + o.summary + o.flat + o.headline, 'after charges', 'signal price');
      return;
    }
    const legs = `buy ${WORD[t.fill_in]} · sell ${WORD[t.fill_out]}`, est = t.fill_in !== 'sweep' || t.fill_out !== 'sweep';
    assert.equal(a.estimated, c.estimated === undefined ? a.estimated : c.estimated);
    // receipt and log row: the account's money, coloured by its sign, each leg named
    assert(o.receipt.includes(`<b class="rs ${cls(t.net_rs)}"${tip(t.net_rs)}>${s0(t.net_rs)}</b>`), o.receipt);
    assert(o.receipt.includes(`after charges · ${legs}`), o.receipt);
    assert(o.receipt.includes(`signal price ${s0(t.pnl_rs)} · `), o.receipt);
    assert.equal(o.receipt.includes('>estimated<'), est);
    // docs/194 panel 59 (25 Dec): the exact figure and the basis are the cell's tooltip. Under the result stands only a basis that is not
    // the usual one ("full-size prices" stood under every result and told nothing).
    const cell = o.rows[0].match(/<td class="r rs ([^"]*)"(?: title="([^"]*)")?>([^<]*)(?:<small>([^<]*)<\/small>)?<\/td>/);
    assert(cell && cell[1] === cls(t.net_rs) && cell[3] === s0(t.net_rs), o.rows[0]);
    const basis = (cell[2] || '').split(' · ').pop();
    assert.equal(cell[2], (Number.isFinite(t.net_rs) ? s2(t.net_rs) + ' · ' : '') + basis, o.rows[0]);
    assert(['full-size prices', 'best-price estimate', 'unpriced', 'basis unknown', 'recovery adjustment'].includes(basis), o.rows[0]);
    assert.equal(cell[4], basis === 'full-size prices' ? undefined : basis, o.rows[0]);
    assert(o.rows[0].includes(`after charges · ${legs}`), o.rows[0]);
    const want = t.adjustment ? '' : t.net_rs > 0 ? 'win' : t.net_rs < 0 ? 'loss' : '';
    assert(new RegExp(`<tr class="t r-[A-Z-]* ${want} (ce|pe)">`).test(o.rows[0]), o.rows[0]);
    assert(o.rows[0].includes(`Capital after ${m0(Math.floor(t.capital_after + 0.4999))}`), o.rows[0]);    // the capital column: the account's cash
    // the counts and the day figure everywhere are the engine's account aggregate
    const count = `${a.wins} won · ${a.losses} lost`;
    assert(o.flat.includes(`${count} after charges`), o.flat);
    assert(o.summary.includes(`${c.book.trades} trade${c.book.trades === 1 ? '' : 's'} · ${count} · <span class="${cls(a.day_rs)}"${tip(a.day_rs)}>${s0(a.day_rs)}</span> after charges`), o.summary);
    assert(o.summary.includes(a.reconciled ? 'Cash checked' : 'cash off'), o.summary);
    assert(o.summary.includes(`before charges: ${s0(c.book.pnl_rs)}.`), o.summary);
    assert(o.headline.startsWith(`<span class="${cls(a.day_rs)}" title="After charges`) && o.headline.endsWith(`>${s0(a.day_rs)} today</span>`), o.headline);
    assert(o.card.includes(`closed · ${a.losses} lost · ${a.wins} won`), o.card);   // 23 Dec: losers first on the account card
    assert(o.bar.includes(`<span class="v ${cls(a.day_rs)}">${m0(a.day_rs)}</span>`), o.bar);
    assert.equal(/ · est\.</.test(o.card), !!a.estimated);                       // the closed-trade cash rests on a weaker leg
    if (c.expect) for (const [k, texts] of Object.entries(c.expect)) for (const text of texts) assert(String(o[k]).includes(text), `${k} lacks "${text}": ${o[k]}`);
  });
}

if (process.exitCode) { console.error('FAILED'); process.exit(1); }
console.log(`PASS ideas184_accounts: ${checks} checks${file ? ' (with engine-produced rows)' : ''}`);
process.exit(0);
