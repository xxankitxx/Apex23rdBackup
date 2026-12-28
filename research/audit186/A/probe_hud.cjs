'use strict';
// Auditor A: fail-before checks on the real app.js (each prints PASS/FAIL; nothing in the workspace is changed).
const fs = require('node:fs');
let h = fs.readFileSync('D:/ApexOptions/tests/ideas184_accounts.cjs', 'utf8');
h = h.slice(0, h.indexOf("if (process.argv.includes('--show'))")).replace("path.join(__dirname, '../apex/static/app.js')", "'D:/ApexOptions/apex/static/app.js'");
const { page, surfaces, trade, acct, book, row, pub } = new Function('require', 'process', '__dirname', h + '\nreturn {page,surfaces,trade,acct,book,row,pub};')(require, process, 'D:/ApexOptions/tests');
const held = JSON.parse(fs.readFileSync(__dirname + '/held_worked.json', 'utf8'));
const strip = (s) => String(s).replace(/\s+/g, ' ');
function open(last, over = {}) {
  const ui = page(), p = { ...held, id: 7, last, best_prem: 97, peak_pts: 0, dir: 1, hold_s: 100, ...over };
  const s = { pos: p, trades: [], book: { name: 'conductor', trades: 0, wins: 0, pnl_pts: 0, pnl_rs: 0, capital: 100000, capital_exact: 100000, open: true }, lot_size: 65 };
  ui.lot(65); ui.set(s); ui.el('pos').innerHTML = ui.bandTemplate(p, s.book); ui.bindBand(); ui.livePos(last, true);
  return { tag: ui.el('hudlivetag').textContent, msg: ui.el('hudlivemsg').textContent, acct: strip(ui.el('posacct').innerHTML), pbtag: ui.el('pbtag').textContent,
    band: [...ui.el('posband').classList._s].join(' '), big: ui.el('pospnl').textContent, cap: ui.el('cap').textContent };
}
const check = (name, ok, seen) => console.log((ok ? 'PASS ' : 'FAIL ') + name + '\n     seen: ' + seen);
// A1: source print 97, account swept asks at 102 (fast market). Last price 101.5.
let o = open(101.5, { fill_entry: 102, buy_fee: 68.3 });
check('A1 an account position under water must not be tagged POSITIVE / "Open gain" without the word rule', !/POSITIVE|GAINING|IN PROFIT|Open gain/.test(o.tag + o.msg) || /rule/i.test(o.tag + o.msg), JSON.stringify(o));
// A2: worked example one tick before its close: last print 103, bids 99 / 98.5 (the sale books -1,576.25)
o = open(103);
check('A2 the account line one tick before the worked close (-1,576.25) must not read as a gain without saying it is valued at the last print', !/class="up"/.test(o.acct) || /last price|last print|not the bid/i.test(o.acct), JSON.stringify(o));
// A3: band colour at last 99 (account -1,205.09)
o = open(99);
check('A3 the band is not coloured green while the account mark is negative', !/t-up/.test(o.band), JSON.stringify(o));
// A4: comparison bar when the account cash is unknown
const unknown = acct({ wins: 0, losses: 0, unknown: 1, net_rs: null, day_rs: null, residual_rs: null, reconciled: null });
const bar = surfaces(pub(trade({ net_rs: null }), book({ acct: unknown }), row(book({ acct: unknown }), { gross: -1576.25 }))).bar;
check('A4 the comparison bar does not show the rule gain in the gain colour when the account cash is unknown', !/class="v up"/.test(bar), strip(bar));
// A5: Lab what-if sentence
const app = fs.readFileSync('D:/ApexOptions/apex/static/app.js', 'utf8');
check('A5 the Lab what-if no longer says the account fills at the last price (false from 23 Dec)', !app.includes('The account fills at the last price'), (app.match(/The account fills at the last price[^<]*/) || [''])[0]);
// A6: engine-row check in tests/ideas184_accounts.cjs contradicts its own zero case
const t = fs.readFileSync('D:/ApexOptions/tests/ideas184_accounts.cjs', 'utf8');
check('A6 the engine-row cue expectation allows a break-even ("flat") result', !t.includes("(t.true_fill ? t.net_rs : t.pnl_pts) > 0 ? 'win' : 'loss'"), 'line: ' + (t.match(/if \(c\.event\)[^\n]*/) || [''])[0]);
// A7: a recovery adjustment is announced as a win
const cue = page().exitCue('CE 25000 15 lots · 97.00 → 110.00 = +13.00 pts / ₹+12,675 (rule price, before charges) · RECOVERY source lost, fresh quote · via x · account after charges ₹+900.00 (buy order book · sell order book) · capital ₹99,324');
check('A7 a RECOVERY adjustment is not flashed as SOLD IN PROFIT', cue !== 'win', 'cue=' + cue);
