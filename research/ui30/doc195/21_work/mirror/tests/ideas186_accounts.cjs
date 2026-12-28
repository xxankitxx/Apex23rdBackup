'use strict';
// docs/186 section 3.1 (A1, A2, A5, A7, A8, A9) and C8: display fixes on apex/static/app.js.
// Uses the harness of tests/ideas184_accounts.cjs (real render functions in Node; no browser, timers or network).
//   node tests/ideas186_accounts.cjs                   the page as it is
//   node tests/ideas186_accounts.cjs --app OTHER.js    another copy (the pre-186 page fails every check here)
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const at = process.argv.indexOf('--app');
const appPath = at > 0 ? process.argv[at + 1] : path.join(__dirname, '../apex/static/app.js');
let h = fs.readFileSync(path.join(__dirname, 'ideas184_accounts.cjs'), 'utf8');
h = h.slice(0, h.indexOf("if (process.argv.includes('--show'))"));
const { page, surfaces, trade, acct, book, row, pub } =
  new Function('require', 'process', '__dirname', h + '\nreturn {page,surfaces,trade,acct,book,row,pub};')(require, process, __dirname);
const app = fs.readFileSync(appPath, 'utf8');
const strip = (s) => String(s).replace(/\s+/g, ' ');

// the worked example of docs/183 held open: rule price 97, the account paid 100.17 through the asks, buy charge 67.59
function open(last, over = {}, legacy = false) {
  const ui = page(), p = { ...trade(), id: 7, last, best_prem: 97, peak_pts: 0, expiry: '2026-12-29', dir: 1, buy_fee: 67.59, hold_s: 100, ...over };
  for (const k of ['exit', 'fill_exit', 'fill_out', 'net_rs', 'fees_rs', 'unpriced', 'pnl_pts', 'pnl_rs', 'capital_after', 'time_out', 't_out']) delete p[k];
  if (legacy) for (const k of ['true_fill', 'fill_entry', 'fill_in', 'buy_fee']) delete p[k];
  const s = { pos: p, trades: [], book: { name: 'conductor', trades: 0, wins: 0, pnl_pts: 0, pnl_rs: 0, capital: 100000, capital_exact: 100000, open: true }, lot_size: 65 };
  ui.lot(65); ui.set(s); ui.el('pos').innerHTML = ui.bandTemplate(p, s.book); ui.bindBand();
  if (legacy) ui.E.posacct = null;
  ui.livePos(last, true);
  return { tag: ui.el('hudlivetag').textContent, msg: ui.el('hudlivemsg').textContent, acct: strip(ui.el('posacct').innerHTML),
    day: ui.el('daypnl').innerHTML, cap: ui.el('cap').textContent };
}
let checks = 0;
const test = (name, fn) => { try { fn(); checks++; } catch (e) { console.error('FAIL ' + name + '\n' + (e.stack || e)); process.exitCode = 1; } };

test('A1: an open account figure says it is valued at the last price, not the bid', () => {
  const o = open(103);                                   // one tick before the worked close books −1,576.25
  assert.match(o.acct, /^Paid 100\.17 · buy order book · by the rule's price 97\.00: <span class="up">\+₹5,850<\/span>$/);
  assert.match(o.day, /^<span class="up" title="Open trade \+₹2,695 on the price paid · at last price · closed trades ₹0">\+₹2,695 with this trade<\/span>$/);
  assert.equal(o.cap, '₹1,02,695');                      // the arithmetic is unchanged
  const old = open(103, {}, true);                       // a source book's / older position: as before, no label
  assert.equal(old.day, '<span class="up" title="Open trade +₹5,850 · closed trades ₹0">+₹5,850 with this trade</span>');
});

test('A2: the live status of a true-fill position is labelled as a rule-price figure', () => {
  let o = open(101.5, { fill_entry: 102, buy_fee: 68.3 });   // rule +4.6 % while the account is under water
  assert.equal(o.tag, 'RULE · POSITIVE (+4.6%)'); assert.match(o.msg, /^Rule-price gain \+4\.6%/);
  assert.match(o.day, /class="down"/);
  o = open(106); assert.equal(o.tag, 'RULE · GAINING (+9.3%)'); assert.match(o.msg, /^Rule-price gain /);
  o = open(120); assert.equal(o.tag, 'RULE · IN PROFIT (+23.7%)'); assert.match(o.msg, /^Rule-price gain /);
  o = open(80); assert.equal(o.tag, 'RULE · STOP DANGER ZONE'); assert.match(o.msg, /rule-price loss is currently/i);
  for (const x of [open(101.5), open(106), open(120), open(80)]) assert(!/Open gain|open loss|\. Loss is/.test(x.msg), x.msg);
  // a source book's / older position keeps its wording
  o = open(101.5, {}, true); assert.equal(o.tag, 'POSITIVE (+4.6%)'); assert.match(o.msg, /^Open gain \+4\.6%/);
  o = open(80, {}, true); assert.equal(o.tag, 'STOP DANGER ZONE'); assert(!/rule/i.test(o.msg), o.msg);
});

test('A5: the Lab notes describe the account\'s fills as they are on the day', () => {
  const i = app.indexOf('function labTrueFill()'), j = app.indexOf('\n}', app.indexOf('function labFillNote()'));
  assert(i > 0 && j > i, 'labTrueFill / labFillNote');
  const note = (S) => new Function('S', app.slice(i, j + 2) + '\nreturn labFillNote();')(S);
  const TRUE = 'The account buys through the asks, sells through the bids and pays charges.';
  assert.equal(note({ pos: { true_fill: true }, book: {} }), TRUE);
  assert.equal(note({ pos: null, book: { acct: { day_rs: 0 } } }), TRUE);
  assert.match(note({ pos: null, book: {} }), /fills at the last price/);          // before the true-fill day: as before
  assert(!/last price|bids/.test(note(null)) && !/last price|bids/.test(note(undefined)));   // unknown: neutral
  assert.equal(new Function(app.slice(i, j + 2) + '\nreturn labTrueFill();')(), null);         // no global S at all
  assert.equal(app.split('saves about one spread').length - 1, 1);                // only inside labFillNote
  assert.equal(app.split('${labFillNote()}').length - 1, 2);                      // both Lab sentences use it
  assert.match(app, /labTrueFill\(\) !== true \? ` · at the last price about/);   // the per-cell claim is dropped on a true-fill day
});

test('A7: an account whose cash is unknown shows "—" with no colour and no bar', () => {
  const unknown = acct({ wins: 0, losses: 0, unknown: 1, net_rs: null, day_rs: null, residual_rs: null, reconciled: null });
  const b = book({ acct: unknown });
  const p = pub(trade({ net_rs: null }), b, row(b, { gross: -1576.25 }));
  let bar = strip(surfaces(p).bar);
  assert.match(bar, /title="Rule prices ₹5,850 before charges"/); assert.match(bar, / · rule prices · cash unknown<\/span>/);
  assert.match(bar, /<span class="track"><\/span> <span class="v ">—<\/span>/);
  assert(!/class="v up"|class="v down"|<i style/.test(bar), bar);
  // the unknown figure does not set the scale of the other bars
  p.variants = [b, { name: 'RAW', trades: 1, wins: 1, pnl_pts: 1, pnl_rs: 100, capital: 100100, open: false }];
  bar = strip(surfaces(p).bar);
  assert.match(bar, /No rules \(RAW\)<\/span> <span class="track"><i style="left:50%;width:50%;/);
  // a known account and a source book are drawn as before
  bar = strip(surfaces(pub(trade(), book())).bar);
  assert.match(bar, /<i style="left:0%;width:50%;[^"]*"><\/i><\/span> <span class="v down">−₹1,576<\/span>/);
});

test('A9: a RECOVERY adjustment is not announced as a win or a loss', () => {
  const ui = page();
  const line = 'CE 25000 15 lots · 97.00 → 110.00 = +13.00 pts / ₹+12,675 (rule price, before charges) · RECOVERY source lost, fresh quote · via x · account after charges ₹+900.00 (buy order book · sell order book) · capital ₹99,324';
  assert.equal(ui.exitCue(line), 'unknown');
  assert.equal(ui.exitCue(line.replace('₹+900.00', '₹-900.00')), 'unknown');
  assert.equal(ui.exitCue(line.replace('· RECOVERY source lost, fresh quote', '· TEST exit')), 'win');   // an ordinary close: as before
});

test('A8: the engine-row check in ideas184_accounts.cjs allows a break-even ("flat") result', () => {
  const t = fs.readFileSync(path.join(__dirname, 'ideas184_accounts.cjs'), 'utf8');
  assert(!t.includes("(t.true_fill ? t.net_rs : t.pnl_pts) > 0 ? 'win' : 'loss'"));
  assert.match(t, /t\.net_rs < 0 \? 'loss' : 'flat'/);
});

test('C8: the peer strip tooltip names the reported instance when the classifier row carries it', () => {
  assert.match(app, /const alias=typeof r\.instance==='string' && r\.instance\?r\.instance:r\.book==='apex_edge'/);
});

if (process.exitCode) { console.error('FAILED'); process.exit(1); }
console.log(`PASS ideas186_accounts: ${checks} checks`);
process.exit(0);
