'use strict';
// Auditor A: drives the real app.js render functions through the harness of tests/ideas184_accounts.cjs (read, not run).
const fs = require('node:fs'), path = require('node:path');
const T = 'D:/ApexOptions/tests/ideas184_accounts.cjs';
let h = fs.readFileSync(T, 'utf8');
h = h.slice(0, h.indexOf("if (process.argv.includes('--show'))"));
h = h.replace("const appPath = arg('--app') || path.join(__dirname, '../apex/static/app.js');", "const appPath = arg('--app') || 'D:/ApexOptions/apex/static/app.js';");
const api = new Function('require', 'process', '__dirname', h + '\nreturn {page,surfaces,trade,acct,book,row,pub,NET,QTY,PAID,SOLD};')(require, process, 'D:/ApexOptions/tests');
const { page, surfaces, trade, acct, book, row, pub, NET } = api;
const strip = (s) => String(s).replace(/\s+/g, ' ');
const show = (title, o, keys) => { console.log('\n=== ' + title); for (const k of keys || Object.keys(o)) if (k !== 'cards') console.log('  ' + k.toUpperCase() + ': ' + strip(o[k]).slice(0, 900)); };

// 1. the engine's own wire for the worked example
const w = JSON.parse(fs.readFileSync(path.join(__dirname, 'wire_worked.json'), 'utf8'));
show('WORKED EXAMPLE (engine-produced wire)', surfaces(w));
console.log('  CUE:', page().exitCue(w.event));
console.log('  HEADER LINE:', strip(surfaces(w).cards).match(/<span>All-in[^<]*<\/span>/)[0]);

// 2. open position, several last prices (held dict as the engine built it)
const held = JSON.parse(fs.readFileSync(path.join(__dirname, 'held_worked.json'), 'utf8'));
function open(last, over = {}, bookOver = {}) {
  const ui = page();
  const p = { ...held, id: 7, last, best_prem: 97, peak_pts: 0, dir: 1, hold_s: 100, ...over };
  const s = { pos: p, trades: [], book: { name: 'conductor', trades: 0, wins: 0, pnl_pts: 0, pnl_rs: 0, capital: 100000, capital_exact: 100000, win_rate: null, open: true, ...bookOver }, lot_size: 65 };
  ui.lot(65); ui.set(s);
  const band = ui.bandTemplate(p, s.book);
  ui.el('pos').innerHTML = band;
  ui.bindBand(); ui.livePos(last, true);
  const pb = ui.el('posband');
  return { pospnl: ui.el('pospnl').textContent, pbtag: ui.el('pbtag').textContent, posacct: strip(ui.el('posacct').innerHTML), cap: ui.el('cap').textContent,
    daypnl: strip(ui.el('daypnl').innerHTML), bandClass: [...pb.classList._s].join(' '), state: pb.dataset.state,
    hudtag: ui.el('hudlivetag').textContent + ' [' + ui.el('hudlivetag').className + ']', hudmsg: ui.el('hudlivemsg').textContent,
    deployed: (band.match(/Capital deployed<\/span><b>[^<]*<\/b>/) || [''])[0], basis: (band.match(/<small class="pb-basis">[^<]*<\/small>/) || [''])[0] };
}
for (const last of [99, 100.2, 101.5, 103, 105, 120]) console.log('\n=== OPEN, last price ' + last, JSON.stringify(open(last), null, 1));
console.log('\n=== OPEN at 103 bought at TOP QUOTE', JSON.stringify(open(103, { fill_in: 'touch', fill_entry: 100, buy_fee: 67.52 }), null, 1));
console.log('\n=== OPEN at 103, buy_fee missing', JSON.stringify(open(103, { buy_fee: undefined }), null, 1));
console.log('\n=== OPEN at 103, fill_entry string', JSON.stringify(open(103, { fill_entry: '100.17' }), null, 1));
console.log('\n=== OPEN at 99, capital_exact absent, capital rounded', JSON.stringify(open(99, {}, { capital_exact: undefined, capital: 98424 }), null, 1));

// 3. closed-row edge cases
const edge = (title, t, a, r, keys) => { const b = book({ acct: a }); show(title, surfaces(pub(t, b, r || row(b, { gross: Number.isFinite(a.day_rs) ? a.day_rs : -1576.25 }))), keys); };
edge('TRUE ZERO NET', trade({ net_rs: 0, pnl_rs: 276.25, pnl_pts: 0.28, capital_after: 100000 }), acct({ wins: 0, losses: 0, flat: 1, net_rs: 0, day_rs: 0, close_rs: 100000, ref_rs: 276.25 }), null);
edge('NET MISSING (rule +5,850)', trade({ net_rs: null }), acct({ wins: 0, losses: 0, unknown: 1, net_rs: null, day_rs: null, residual_rs: null, reconciled: null, incomplete: 1 }),
  row(book(), { gross: -1576.25, basis: 'net_unverified', estimated: null }));
edge('NET is a STRING', trade({ net_rs: '-1576.25' }), acct(), null, ['receipt', 'rows', 'flat']);
edge('NET NaN->null on wire, fees missing', trade({ fees_rs: null }), acct({ fees_rs: null, incomplete: 1 }), row(book(), { gross: -1576.25, basis: 'net_unverified', estimated: null }), ['receipt', 'card', 'summary']);
edge('fill_entry missing', trade({ fill_entry: null }), acct({ incomplete: 1 }), row(book(), { gross: -1576.25, basis: 'net_unverified', estimated: null }), ['receipt', 'rows', 'announce', 'card']);
edge('TINY LOSS -0.30', trade({ net_rs: -0.3, capital_after: 99999.7 }), acct({ net_rs: -0.3, day_rs: -0.3, close_rs: 99999.7 }), null, ['receipt', 'flat', 'headline', 'summary', 'bar', 'card']);
edge('TINY GAIN +0.30 (rule loss)', trade({ net_rs: 0.3, pnl_rs: -100, pnl_pts: -0.1, capital_after: 100000.3 }), acct({ wins: 1, losses: 0, net_rs: 0.3, day_rs: 0.3, close_rs: 100000.3, ref_rs: -100, rule_loss_cash_gain: 1 }), null, ['receipt', 'flat', 'headline', 'summary', 'bar', 'card']);

// 4. account inactive / unverified / incomplete rows on the cards
for (const [title, r] of [
  ['inactive true-fill day', { book: 'conductor', active: false, basis: 'inactive', estimated: null, acct: null, true_fills: true }],
  ['active, empty, basis net_order_book', row(book({ trades: 0, acct: undefined }), { gross: 0, trades: 0, fills: null, acct: null })],
  ['holding, open bought sweep, buy_fee missing (publisher says net_order_book)', row(book({ trades: 0 }), { gross: 0, trades: 0, fills: null, acct: null, holding: true, open_fill_in: 'sweep' })],
]) {
  const ui = page(), host = {};
  ui.renderSummitLive(host, { features: ['entry'], parallel: [r] });
  const c = host.hh.slice(host.hh.indexOf('summitPrimary'));
  console.log('\n=== CARD: ' + title + '\n  ' + strip(c.slice(0, c.indexOf('</div></div>'))).slice(0, 700) + '\n  HEADER: ' + strip(host.hh).match(/<span>All-in[^<]*<\/span>/)[0]);
}

// 5. exit cue strings
const ui = page();
for (const x of [
  'CE 25000 15 lots · 97.00 → 103.00 = +6.00 pts / ₹+5,850 (rule price, before charges) · TEST · via s · account after charges ₹-0.00 (buy order book · sell order book) · capital ₹1,00,000',
  'CE 25000 15 lots · 97.00 → 103.00 = +6.00 pts / ₹+5,850 (rule price, before charges) · TEST · via s · account after charges ₹+0.00 (buy order book · sell order book) · capital ₹1,00,000',
  'CE 25000 15 lots · 97.00 → 110.00 = +13.00 pts / ₹+12,675 (rule price, before charges) · RECOVERY source lost, fresh quote · via x · account after charges ₹+900.00 (buy order book · sell order book) · capital ₹99,324',
  'CE 25000 15 lots · 97.00 → 103.00 = +6.00 pts / ₹+5,850 (rule price, before charges) · TEST · via s · account after charges unknown (buy order book · sell order book) · capital ₹98,424',
  'CE 25000 15 lots · 97.00 → 103.00 = +6.00 pts / ₹+5,850 (rule price, before charges) · TEST · via s · account after charges ₹+12.50 estimated (buy no quote (rule price) · sell no quote (rule price)) · capital ₹98,424',
]) console.log('\n=== CUE ' + ui.exitCue(x) + ' <= ' + x.slice(x.indexOf('account after')));

// 6. more than 25 closed trades: counts come from the aggregate, list is the newest 25
{
  const ts = Array.from({ length: 25 }, () => trade());
  const a = acct({ trades: 30, losses: 30, net_rs: 30 * NET, day_rs: 30 * NET, ref_rs: 30 * 5850, close_rs: 100000 + 30 * NET });
  const b = book({ trades: 30, wins: 30, pnl_rs: 175500, acct: a });
  const p = pub(trade(), b); p.trades = ts;
  show('30 CLOSES, 25 PUBLISHED', surfaces(p), ['summary', 'flat']);
}
