// test_oracle.mjs (25 Dec 2026): checks oracle.mjs against recorded facts of 23 and 24 Dec, never against its own output.
//   node research/ui30/check/test_oracle.mjs                 the quick parts, about 40 s
//   node research/ui30/check/test_oracle.mjs evidence23      one recorded file, line by line, about 25 s (also evidence24)
//   node research/ui30/check/test_oracle.mjs apex|orb|loss|ce     the test server's publications around one trade
//   node research/ui30/check/test_oracle.mjs sweep-loss | sweep-apex:1/2 | sweep-orb:2/4 | sweep-ce:1/3     every publication of a recording, or of one part of it
//   node research/ui30/check/test_oracle.mjs show-orb@10:14:00     prints what the first screen must show at that second of a recording (no check),
//                                                             remembering the 75 s before it, or all since a start: show-orb@10:14:00@10:00:10
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import readline from 'node:readline';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';
import {patch} from '../rig/patch.mjs';
import {Minutes} from '../rig/minute.mjs';
import {expected, exits, charge, netAt, costInOut, allIn, total, printed, points, bucket, steadyWord, nearSignal, rupees, ROWS, RULES} from './oracle.mjs';

const UI = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), APEX = path.resolve(UI, '../..');
const read = f => JSON.parse(fs.readFileSync(path.resolve(APEX, f), 'utf8')), clock = t => new Date((t + 19800) * 1000).toISOString().slice(11, 19);
const near = (a, b, by, what) => assert.ok(Math.abs(a - b) <= by, `${what}: ${a} is not ${b} (within ${by})`);
const DAYS = Object.fromEntries(['2026-12-23', '2026-12-24'].map(d => [d, read(`data/paper/${d}.json`)]));
const TRADES = Object.fromEntries(Object.entries(DAYS).map(([d, books]) => [d, books.conductor.trades]));      // oldest first
const base = (day, at) => ({now: `${day} ${clock(at)}`, published_s: at, mode: 'live', feed: 'LIVE', phase: 'CTS', health: {lag_s: 0}, w0: '2026-12-29', heroes: [], trades: [], pos: null, lot_size: 65, slice_limit: 1755});
const lines = f => readline.createInterface({input: fs.createReadStream(path.resolve(APEX, f))});

// The untouched page's own score (24 Dec), asked the same question. Only the repairs may part the two.
globalThis.window = {evidenceObserver: true};
createRequire(import.meta.url)('../build/static_before/insight-model.js');
const original = (s, who, x) => { const c = globalThis.window.ApexEvidence.callTotal(s, who, x); return {total: c.total, n: c.n, x: Object.fromEntries(c.rows.filter(r => r.weight > 0).map(r => [r.id, r.x ?? null]))}; };

// The six-row score the real observer wrote down for that second of a held trade (agents/04_work/in24.jsonl); the tapes have none.
let SIX = null;
function sixRow(t) {
  SIX ??= fs.readFileSync(path.join(UI, 'agents/04_work/in24.jsonl'), 'utf8').trim().split('\n').map(l => JSON.parse(l)).filter(r => !r.halted && r.reading).map(r => ({at: r.at, net: r.reading[0], coverage: r.reading[1], strike: r.contract[0], side: r.contract[1]}));
  let lo = 0, hi = SIX.length; while (lo < hi) { const m = (lo + hi) >> 1; if (SIX[m].at <= t) lo = m + 1; else hi = m; }
  return SIX[lo - 1] && t - SIX[lo - 1].at <= 2 ? SIX[lo - 1] : null;
}

// The test server's publications as it sends them (rig/server.mjs dress() and file()): its tape, and the day's own row a minute for
// which side now, market conditions, side watch, held-up options and the Lab's sentence. The Lab's numbers were not recorded.
function* tape(name, from, to) {                                        // {t, s: state, f: side files}
  const dir = path.join(UI, 'rig/tape', name), head = JSON.parse(fs.readFileSync(path.join(dir, 'head.json'), 'utf8')), day = new Minutes(APEX, '2026-12-24', {});
  let s = null, f = {};
  for (const [start, minute] of head.minutes) {
    if (start + 60 <= from) continue;
    if (start > to) return;
    for (const line of zlib.gunzipSync(fs.readFileSync(path.join(dir, minute + '.gz'))).toString('utf8').split('\n')) {
      const r = JSON.parse(line);
      if (r.s) s = patch(s, r.s);
      if (r.f) { f = {...f}; for (const k in r.f) f[k] = patch(f[k], r.f[k]); }
      if (r.t >= from && r.t <= to) yield {t: r.t, s: day.publication(s, r.t), f: {...f, six: sixRow(r.t), side_watch: day.side_watch(r.t, 0), premium_hold: day.premium_hold(r.t, 0), forecast_lab: day.forecast_lab(r.t, 0)}};
    }
  }
}

const PARTS = {
  // The eight account trades: money, charges, percent, capital, names and the words of the receipt.
  trades() {
    const days = {'2026-12-23': [5083.38, 2, 2], '2026-12-24': [18631.08, 2, 2]};          // docs/187, agents/13: day results
    const names = {apex_edge: 'Pullback after a strong Nifty move', spot_orb45: "Break of the first 45 minutes' range", noise_brk: 'Nifty leaves its usual range for that time'};
    let n = 0;
    for (const day in TRADES) {
      let capital = 100000; const done = [];
      for (const t of TRADES[day]) {
        done.unshift(t); n++;
        const e = expected({...base(day, t.t_out + 1), trades: [...done], book: {capital_exact: t.capital_after}}), T = e.trade;
        const buy = charge(t.qty, t.fill_entry * t.qty, true), sell = charge(t.qty, t.fill_exit * t.qty, false);
        near(buy, t.buy_fee, .005001, 'purchase charge'); near(buy + sell, t.fees_rs, .010001, 'both charges');
        near((t.fill_exit - t.fill_entry) * t.qty - buy - sell, t.net_rs, .010001, 'net from its own prices and charges');
        assert.equal(T.netRs, t.net_rs); capital += T.netRs; near(capital, t.capital_after, .006, 'capital after the trade');
        near(T.netPct, 100 * t.net_rs / (t.fill_entry * t.qty), 1e-9, 'percent');
        assert.deepEqual([e.status, e.fields.book.value, T.strike, T.side, T.units, T.lots, T.paid, T.now, T.expiry], ['sold', names[t.src], t.strike, t.rr, t.qty, t.lots, t.fill_entry, t.fill_exit, '2026-12-29']);
        assert.deepEqual(e.checks, []);
      }
      const e = expected({...base(day, done[0].t_out + 1), trades: done});
      assert.deepEqual([e.trade.today.rs, e.trade.today.won, e.trade.today.lost], days[day]);
    }
    const [a, b] = TRADES['2026-12-24'].map(t => expected({...base('2026-12-24', t.t_out + 1), trades: [t]}).trade.receipt);
    assert.equal(a.text, 'SOLD +₹20,810 · Pullback 25500 PUT · target · 17 min · best-price estimate');        // doc194/12, word for word
    assert.equal(b.detail.line, '10:26 · Opening range · 25450 PUT · 27 min · +₹13,338 · Profit lock');         // agents/18, word for word
    // every other account that books its own prices (42 of them): the result to the paisa, and the size is the largest that cash and charge allow
    let more = 0, tight = 0; const accounts = new Set();
    for (const day in TRADES) for (const [name, b] of Object.entries(DAYS[day])) { let cash = 100000;
      for (const t of b?.trades || []) { if (t.true_fill && t.fill_entry != null && t.net_rs != null) {
        const cost = q => q * t.fill_entry + charge(q, q * t.fill_entry, true), free = Math.floor(cash / (t.fill_entry * 65) + 1e-9) * 65; more++; accounts.add(name);
        near(t.fill_exit * t.qty - charge(t.qty, t.fill_exit * t.qty, false) - cost(t.qty), t.net_rs, .0100001, `result of ${name}`);
        assert.ok(cost(t.qty) <= cash + .01 && cost(t.qty + 65) > cash, `size of ${name}`); if (t.fill_in === 'touch' || free !== t.qty) assert.equal(allIn(cash, t.fill_entry), t.qty); if (free !== t.qty) tight++; }
      cash = t.capital_after ?? cash; } }
    assert.equal(tight, 2);                                              // 650 not 715, and 325 not 390 units: the charge took one lot
    return `${n} trades to the paisa, both day results, capital after every trade; ${more} trades of ${accounts.size} accounts to the paisa and in the all-in size, ${tight} of them a lot smaller because of the charge`;
  },

  // Every held second of 24 Dec as agent 04 rebuilt it: the average, the points and how often the word changes (doc194/05).
  words() {
    const say = (now, total, seconds) => { let m = steadyWord(null, 'k', 0, {take: 30, cheaper: 0, away: -30}[now], 5); for (let s = 1; s <= seconds; s++) m = steadyWord(m, 'k', s, total, 5); return m.now; };    // doc194/05: "5 points or more past the line, or after 10 seconds past it"
    assert.deepEqual([say('cheaper', 25, 1), say('cheaper', 24.9, 10), say('cheaper', 24.9, 11), say('take', 15, 1), say('take', 15.1, 10), say('take', 15.1, 11), say('cheaper', -25, 1), say('away', -15.1, 10), say('away', -15, 1)], ['take', 'cheaper', 'take', 'cheaper', 'take', 'cheaper', 'away', 'away', 'cheaper']);
    let same = 0;
    for (const f of ['totals.json', 'totals_minute.json']) for (const rows of Object.values(read(`research/ui30/agents/07_work/${f}`)))
      for (const [, saved, n, x] of rows) { const v = ROWS.map(([id]) => x[id] ?? null); near(total(v) ?? 0, saved, 1e-6, 'total'); assert.equal(v.filter(q => q !== null).length, n); same++; }
    const day = '2026-12-24', groups = new Map(), raw = [], steady = []; let n = 0, waits = 0, arrows = 0;
    for (const l of fs.readFileSync(path.join(UI, 'agents/04_work/in24.jsonl'), 'utf8').trim().split('\n')) { const r = JSON.parse(l), k = r.trade.join(); groups.has(k) ? groups.get(k).push(r) : groups.set(k, [r]); }
    for (const list of groups.values()) {
      const dots = []; let memory = null, was = null, word = null, a = 0, b = 0;
      for (const r of list) {
        const [key, t_in, , src] = r.trade, [strike, side, qty] = r.contract, m = r.m, at = r.at, f = m?.forecast?.[side], lean = /(slight|clear) lean (up|down)/i.exec(m?.lab || '');
        const s = {...base(day, at), blackout: {on: r.halted}, pos: {key, t_in, src, strike, rr: side, qty, lots: qty / 65, expiry: '2026-12-29'},
          voice: {t: at, now: m?.now ?? null, hold: m?.held?.key === key ? {cond: {readings: m.held.conditions.map(c => ({dir: c[1]}))}} : null},
          forecast: {t: at, expiry: '2026-12-29', rows: f ? [{side, ...f}] : []}};
        const files = {six: {net: r.reading[0], coverage: r.reading[1], at, strike, side}, agree: r.a + r.d ? {ok: true, day, trade: {key, t_in}, agree: Array(r.a).fill({}), disagree: Array(r.d).fill({})} : null,
          side_watch: m && {ok: true, day, expiry: '2026-12-29', made: at, calls: m.watch.CE, puts: m.watch.PE},
          premium_hold: m && {ok: true, day, expiry: '2026-12-29', t: clock(at).slice(0, 5), events: ['CE', 'PE'].flatMap(q => Array(m.premium[q]).fill({active: true, side: q}))},
          forecast_lab: m?.lab && {ok: true, t: at, path: [{h: 120, sd: 10, mu: !lean ? 0 : (lean[1].toLowerCase() === 'clear' ? 5 : 2) * (lean[2].toLowerCase() === 'up' ? 1 : -1)}]}};
        const e = expected(s, files, null, memory), F = e.fields; memory = e.memory; n++;
        const o = original({...s, forecast: {rows: s.forecast.rows.map(q => ({...q, tag: 'exe'}))}}, files.six, {agree: files.agree, side: files.side_watch, hold: files.premium_hold, lab: {plain: {rows: [{k: 'way', text: m?.lab}]}}});
        if (!r.halted) { near(F.total.value ?? 0, o.total ?? 0, 1e-6, 'the original total'); assert.equal(F.answered.value ?? 0, o.n); for (const x of e.rows) near(x.value ?? 9, o.x[x.id] ?? 9, 1e-9, x.id); }
        assert.equal(e.rows.length, 9); assert.equal(e.rows.reduce((q, x) => q + (x.points ?? 0), 0), F.printed.value, 'points add up');
        for (const x of e.rows) assert.ok(!(x.value * x.points < 0), 'a point has the sign of its reading');
        if (r.halted) { assert.equal(F.total.state, 'PAUSED'); continue; }
        if (F.answered.value >= 3 && F.total.ageMs === 0) { dots.push([at, F.total.value]); const m = dots.filter(d => d[0] <= at - 60).at(-1), T = dots.map(d => d[1]);
          assert.deepEqual([F.atPurchase.value, F.lowest.value, F.highest.value], [T[0], Math.min(...T), Math.max(...T)], 'first, lowest and highest'); near(F.sincePurchase.value, T.at(-1) - T[0], 1e-6, 'since the purchase');
          m && at - 60 - m[0] <= 5 ? (near(F.moveMinute.value, F.total.value - m[1], 1e-6, 'against a minute ago'), arrows++) : assert.equal(F.moveMinute.value, null); }
        const now = bucket(F.total.value, F.answered.value);
        if (was !== null && now !== was) a++; if (word !== null && F.word.value !== word) b++;
        was = now; word = F.word.value; if (F.note.value) waits++;
      }
      raw.push(a); steady.push(b);
    }
    assert.deepEqual([raw, steady], [[28, 64, 10, 56], [4, 4, 0, 6]]);        // published in doc194/05: 158 changes, then 14
    return `${same} rebuilt totals equal, ${n} held seconds equal to the original score reading by reading: points always add up, word changes ${raw.join('/')} raw and ${steady.join('/')} steadied, ${waits} seconds "at the line", ${arrows} arrows against a minute ago`;
  },

  // Every reading on made-up answers against the untouched page's own score, for a held call and a held put. Then the least number of
  // answers (3), "thin" (three or fewer readings take a side, doc194/10) and the mark of the purchase, which never moves.
  scores() {
    const day = '2026-12-24', at = Date.parse(day + 'T10:14:00+05:30') / 1000, t_in = at - 600; let n = 0;
    const ask = (q, x, memory, now = at) => { n++;
      const key = `NIFTY|OPT|2026-12-29|25450|${q}`, trade = {key, t_in}, own = {ok: true, day, expiry: '2026-12-29'};
      const s = {...base(day, now), pos: {key, t_in, src: 'apex_edge', strike: 25450, rr: q, qty: 65, lots: 1, expiry: '2026-12-29'},
        voice: {t: now, now: x.now ?? null, hold: x.cond ? {cond: {readings: x.cond.map(dir => ({dir}))}} : null},
        forecast: {t: now, expiry: '2026-12-29', rows: x.f ? [{strike: 25450, side: q, tag: 'held', up: x.f[0], down: x.f[1]}] : []}};
      const files = {six: x.six && {net: x.six[0], coverage: x.six[1], at: now, strike: 25450, side: q}, agree: x.agree && {ok: true, day, trade, agree: Array(x.agree[0]).fill({}), disagree: Array(x.agree[1]).fill({})},
        side_watch: x.watch && {...own, made: now, calls: q === 'CE' ? x.watch : 'unsettled', puts: q === 'PE' ? x.watch : 'unsettled'}, premium_hold: x.hold && {...own, t: '10:13', events: x.hold.map(side => ({active: true, side}))},
        trade_card: x.desks && {ready: true, day, made: now, t: '10:13', trade, desks: [{readings: x.desks.map(verdict => ({verdict}))}]}, forecast_lab: x.lab && {ok: true, t: now, path: [{h: 120, mu: x.lab[0], sd: 10}]}};
      const e = expected(s, files, null, memory), o = original(s, files.six || {strike: 25450, side: q}, {agree: files.agree, side: files.side_watch, hold: files.premium_hold, card: files.trade_card, lab: x.lab && {plain: {rows: [{k: 'way', text: x.lab[1]}]}}});
      for (const r of e.rows) near(r.value ?? 9, o.x[r.id] ?? 9, 1e-9, `${r.id} of a ${q} at ${JSON.stringify(x)}`); assert.equal(e.fields.answered.value ?? 0, o.n); return e; };
    for (const [q, o, up, down] of [['CE', 'PE', 'up', 'down'], ['PE', 'CE', 'down', 'up']]) { const w = q === 'CE' ? 1 : -1;
      for (const six of [[40, 80], [-30, 60], [10, 25], [10, 24], [0, 90]]) ask(q, {six});
      for (const f of [[.5, .4], [.4, .5], [.7, .2], [.2, .7], [.5, .5], [.4, .15], [.4, .16]]) ask(q, {f});
      for (const cond of [[1], [-1, -1], [1, 0, -1], [1, 1, -1, 0, 0], [0, 0]]) ask(q, {cond});
      for (const side of [q, o, null]) for (const score of [1, 2, 3, 4, 5]) ask(q, {now: {side, score}});
      for (const agree of [[1, 0], [0, 1], [2, 1], [1, 3], [0, 0]]) ask(q, {agree});
      for (const watch of ['clear', 'away', 'unsettled', 'waiting']) ask(q, {watch});
      for (const hold of [[q], [o], [q, o], []]) ask(q, {hold});
      for (let more = 0; more < 5; more++) for (let fewer = 0; fewer < 5; fewer++) ask(q, {desks: [...Array(more).fill('more'), ...Array(fewer).fill('fewer'), 'same']});
      for (const [mu, text] of [[0, 'no lean'], [1.49, 'no lean'], [1.5, `slight lean ${up}`], [3.49, `slight lean ${up}`], [3.5, `clear lean ${up}`], [-1.49, 'no lean'], [-1.5, `slight lean ${down}`], [-3.49, `slight lean ${down}`], [-3.5, `clear lean ${down}`]]) ask(q, {lab: [w * mu, text]});
      const full = {six: [40, 80], f: [.5, .4], cond: [1, 1, 0], now: {side: q, score: 4}, agree: [2, 1], watch: 'clear', hold: [q], desks: ['fewer'], lab: [5 * w, `clear lean ${up}`]}, first = k => Object.fromEntries(Object.entries(full).slice(0, k));
      for (let k = 0; k <= 9; k++) { const F = ask(q, first(k)).fields; assert.equal(F.word.value, k < 3 ? 'TOO FEW ANSWERS' : 'HOLD', `word on ${k} answers`); if (k >= 3) assert.equal(F.thin.value, k === 3, `thin on ${k} answers`); }
      assert.equal(ask(q, {...first(3), now: {side: null, score: 0}}).fields.thin.value, true, 'a reading that is neither for nor against takes no side');
      const a = ask(q, full), b = ask(q, {...full, six: [-40, 80]}, a.memory, at + 5).fields; near(b.atPurchase.value, a.fields.total.value, 1e-9, 'the mark of the purchase'); near(b.sincePurchase.value, b.total.value - a.fields.total.value, 1e-9, 'since the purchase'); assert.ok(b.total.value < a.fields.total.value - 5); }
    return `${n} sets of made-up answers for a call and a put: every reading equals the original score, TOO FEW ANSWERS under three, thin up to three, the mark of the purchase stays`;
  },
  // Buying and selling at once, at the eight purchases (doc194/13 section 6, its own table), and the real quantity bought.
  costs() {
    const rs = {'2026-12-23': [417, 440, 534, 437], '2026-12-24': [527, 636, 693, 620]}, pts = {'2026-12-23': [1.5, 1.6, 1.6, 1.3], '2026-12-24': [1.4, 1.4, 1.5, 1.4]}; let lots = 0;
    for (const day in TRADES) { let cash = 100000;
      TRADES[day].forEach((t, i) => {
        const c = costInOut({units: t.qty, bid: t.entry_bid, ask: t.entry_ask, delta: t.delta_in});
        assert.equal(Math.round(c.rs), rs[day][i]); near(c.points, pts[day][i], .0500001, 'Nifty points'); assert.ok(c.atLeast);
        assert.equal(allIn(cash, t.entry_ask), t.qty, `all-in units of trade ${i + 1} on ${day}`); lots++; cash = t.capital_after; }); }
    assert.deepEqual([allIn(13200, 100), allIn(13200, 100, 1755, [[100, 65], [110, 900]], 65), allIn(13200, 100, 1755, [[100, 65], [110, 60]], 65)], [130, 65, 130], 'a dearer second offer takes a lot, offers that are too few do not');
    near(netAt(165.3, 780, 149.9, 76.27), 11664.521, .001, "the observer's own sale result, 24 Dec 10:15:45");
    return `16 cost figures of doc194/13, ${lots} all-in quantities, the observer's 11,664.521`;
  },

  // Which exit is really nearest (agents/13): the option stop at every purchase, the floor once a profit is locked.
  exits() {
    const nifty = []; let n = 0;
    for (const day in TRADES) for (const t of TRADES[day]) if (t.src !== 'noise_brk') {
      const orb = t.src === 'spot_orb45', p = {rr: t.rr, entry: t.entry, last: t.entry, g: {delta: t.delta_in}, on_spot: orb, hard_stop_pct: orb ? 10 : null, premium_stop_pct: orb ? null : 10, premium_target_pct: orb ? null : 20, stop_spot: t.stop_spot, target_spot: t.target_spot};
      const e = exits(p, t.spot_in); assert.equal(e.stop.kind, 'option'); near(e.stop.price, t.entry * .9, 1e-9, 'option stop'); assert.equal(e.near, null); n++;
      if (orb) nifty.push(Math.round(e.list.find(x => x.role === 'stop' && x.kind === 'nifty').points)); else near(e.target.price, t.entry * 1.2, 1e-9, 'option target');
      for (const [share, says] of [[.039, 'stop'], [.041, null]]) assert.equal(exits({...p, last: t.entry * (.9 + share)}, t.spot_in).near, says, 'near: within 4 % of the entry price (voice.py)');
      if (/^STOP \(premium/.test(t.reason)) assert.equal(exits({...p, last: t.exit}, t.spot_in).near, 'stop');
      if (/^TARGET/.test(t.reason)) assert.equal(exits({...p, last: t.exit}, t.spot_in).near, 'target');
    }
    assert.deepEqual(nifty, [114, 117, 119]);
    const t = TRADES['2026-12-24'][1], e = exits({rr: 'PE', entry: t.entry, last: 178.9, best_prem: 186.4, g: {delta: t.delta_in}, on_spot: true, hard_stop_pct: 10, stop_spot: t.stop_spot, target_spot: t.target_spot, lock_armed: true, lock_floor: 167.76}, t.spot_in);
    assert.deepEqual([e.stop.kind, e.stop.price, e.stop.rupees], ['floor', 167.76, 11.14]); near(.9 * 186.4, 167.76, 1e-9, 'floor');
    return `${n} purchases: option stop nearest, Nifty stop ${nifty.join(', ')} points away; locked floor 167.76 nearest at 178.90`;
  },

  // Whole points: the report's own example and random answers.
  points() {
    assert.deepEqual(points([.16, 1, -1, 0, 0, 0, 0, 0], 2), [2, 12, -12, 0, 0, 0, 0, 0]);          // equal remainders of 12.5 and -12.5: the lower share first (agents/05_work/paste.js)
    assert.deepEqual(points([.5, .5, .5], 50), [17, 17, 16]); assert.deepEqual([printed(19.91).value, printed(-19.8).value, printed(20).value], [19, -19, 20]);     // agents/05
    let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, N = 40000;
    for (let i = 0; i < N; i++) {
      const v = ROWS.map(() => rnd() < .3 ? null : rnd() < .4 ? [-1, -.75, -.5, 0, .5, .75, 1][Math.floor(rnd() * 7)] : 2 * rnd() - 1), t = total(v), p = printed(t), n = v.filter(x => x !== null).length;
      if (t !== null) assert.ok(Math.abs(p.value - t) <= .5 + 1e-9 || Math.abs(t) < 20 && Math.abs(p.value) === 19 && Math.abs(t) > 19, `${t} printed as ${p.value}`);
      for (const whole of [p.value, p.also]) if (whole !== null) { const out = points(v, whole); assert.equal(out.reduce((a, b) => a + (b ?? 0), 0), whole);
        out.forEach((b, k) => { assert.equal(b === null, v[k] === null); if (b !== null) { assert.ok(!(b * v[k] < 0)); assert.ok(Math.abs(b - 100 * v[k] / n) < 2); } }); }
    }
    return `the report's example and ${N} random sets of answers`;
  },

  // Age limits and "another trade": one real publication of 24 Dec 10:14, then the same one with a single thing wrong.
  ages() {
    const T = Date.parse('2026-12-24T10:14:00+05:30') / 1000; let r = null; for (r of tape('orb', T, T + .4)) break;
    const p = r.s.pos, at = r.s.published_s, day = '2026-12-24', M = {now: {side: 'PE', score: 3}, t: at, hold: {cond: {readings: [{dir: 1}, {dir: 1}, {dir: 1}, {dir: -1}, {dir: 0}]}}};
    const S = {...r.s, voice: M}, F = {...r.f, six: {net: 20, coverage: 80, at, strike: p.strike, side: p.rr}, forecast_lab: {ok: true, t: at, path: [{h: 120, mu: -5, sd: 10}]},
      side_watch: {ok: true, day, expiry: p.expiry, made: at - 60, calls: 'away', puts: 'clear'}, premium_hold: {ok: true, day, expiry: p.expiry, t: '10:12', events: [{side: 'PE', active: true}]}};
    const get = (s, f, id) => expected(s, f).rows.find(x => x.id === id), good = expected(S, F);
    assert.equal(good.fields.answered.value, 9); assert.deepEqual(good.rows.map(x => x.state), Array(9).fill('LIVE'));
    const late = [['forecast', {...S, forecast: {...S.forecast, t: at - 5.1}}, F], ['conditions', {...S, voice: {...M, t: at - 5.1}}, F], ['sidenow', {...S, voice: {...M, t: at - 5.1}}, F],
      ['sidewatch', S, {...F, side_watch: {...F.side_watch, made: at - 151}}], ['premium', S, {...F, premium_hold: {...F.premium_hold, t: '10:10'}}], ['desks', S, {...F, trade_card: {...F.trade_card, made: at - 13}}],
      ['desks', S, {...F, trade_card: {...F.trade_card, t: '10:10'}}], ['lab', S, {...F, forecast_lab: {...F.forecast_lab, t: at - 11}}]];
    for (const [id, s, f] of late) { const x = get(s, f, id); assert.deepEqual([x.value, x.state, x.points], [null, 'OLD', null], id); }
    const wrong = [['forecast', {...S, forecast: {...S.forecast, expiry: '2027-01-05'}}, F], ['forecast', {...S, forecast: {...S.forecast, rows: S.forecast.rows.filter(x => x.strike !== p.strike), near: []}}, F],
      ['sidewatch', S, {...F, side_watch: {...F.side_watch, expiry: '2027-01-05'}}], ['sidewatch', S, {...F, side_watch: {...F.side_watch, day: '2026-12-23'}}], ['premium', S, {...F, premium_hold: {...F.premium_hold, day: '2026-12-23'}}],
      ['books', S, {...F, agree: {...F.agree, trade: {...F.agree.trade, t_in: p.t_in - 9}}}], ['desks', S, {...F, trade_card: {...F.trade_card, trade: {...F.trade_card.trade, t_in: p.t_in - 9}}}],
      ['evidence', S, {...F, six: {...F.six, strike: p.strike + 50}}], ['lab', S, {...F, forecast_lab: {ok: false}}]];
    for (const [id, s, f] of wrong) assert.equal(get(s, f, id).value, null, id);
    // the forecast of exactly this option: a neighbour's numbers are never taken, whether its row comes first or stands alone
    const rowsOf = [...S.forecast.rows, ...(S.forecast.near || [])], own = rowsOf.find(x => x.strike === p.strike && x.side === p.rr), other = {...own, up: .9, down: .1};
    const beside = [{...other, strike: p.strike + 50}, {...other, strike: p.strike - 50}, {...other, side: p.rr === 'PE' ? 'CE' : 'PE'}], said = (rows, near) => get({...S, forecast: {...S.forecast, rows, near}}, F, 'forecast').value;
    near(said([...beside, own], []), (own.up - own.down) / .25, 1e-9, 'the own forecast'); near(said(beside, [...beside, own]), (own.up - own.down) / .25, 1e-9, 'the own forecast in the extra list');
    assert.equal(said(beside, beside), null, 'a neighbour is no answer');
    // a stopped feed: the number stays with its age, the word goes after 60 s, and nothing passes to another fill
    const say = (s, f, now, m) => { const e = expected(s, f, now * 1000, m); return [e.fields.total.value, e.fields.total.state, e.fields.word.value, Math.round(e.fields.total.ageMs / 1000)]; }, v = good.fields.total.value;
    assert.deepEqual(say({...S, blackout: {on: true}}, F, at + 3, good.memory), [v, 'PAUSED', good.fields.word.value, 3]);
    assert.deepEqual(say(S, F, at + 30, good.memory).slice(0, 2), [v, 'PAUSED']); assert.deepEqual(say(S, F, at + 61, good.memory), [v, 'OLD', null, 61]);
    const blind = {...F, nifty_breadth: null, observer: null}, sell = (now, pos) => expected({...S, pos}, blind, now * 1000, good.memory).fields.saleNet.value; assert.ok(good.fields.saleNet.value !== null);
    assert.deepEqual([sell(at + 3, p), sell(at + 12, p), sell(at + 3, {...p, t_in: p.t_in + 1})], [good.fields.saleNet.value, null, null]);
    assert.equal(expected({...S, blackout: {on: true}, pos: {...p, t_in: p.t_in + 1}}, blind, (at + 3) * 1000, good.memory).fields.total.value, null);
    return `9 readings live, ${late.length} too old and ${wrong.length} of another trade, day or expiry refused; pauses of 3, 30 and 61 s; the sale figure kept under 10 s; nothing carried to another fill`;
  },

  // How near a signal is: the engine's own numbers at the seven purchases of the pair, and the three moments of agents/18.
  // One thing is not published: its figures are missing, never a number made from the rest, and nothing stops.
  missing() {
    const T = h => Date.parse(`2026-12-24T${h}+05:30`) / 1000, one = h => { for (const r of tape('orb', T(h), T(h) + .01)) return r; };
    const {s, f} = one('10:24:30'), sold = one('10:26:49'), empty = [(o, k) => { const c = {...o}; delete c[k]; return c; }, (o, k) => ({...o, [k]: null})]; let n = 0;
    assert.ok(expected(s, f).fields.netRs.value > 20000);
    for (const cut of empty) {
      const held = k => { n++; return expected({...s, pos: cut(s.pos, k)}, f).fields; }, over = k => { n++; return expected({...sold.s, trades: [cut(sold.s.trades[0], k), ...sold.s.trades.slice(1)]}, sold.f); };
      const q = held('qty'); for (const k of ['netRs', 'netPct', 'bestRs', 'moneyIn', 'costRs', 'waitingRs', 'saleNet']) assert.equal(q[k].value, null, `quantity missing: ${k}`);
      for (const k of ['fill_entry', 'buy_fee', 'last']) assert.equal(held(k).netRs.value, null, k);
      const u = expected({...s, pos: cut({...s.pos, max_hold_s: 1800}, 't_in')}, f).fields; assert.deepEqual([u.heldS.value, u.leavesInS.value], [null, null]);
      for (const k in s.pos) held(k);
      for (const k of ['qty', 'fill_entry']) assert.equal(over(k).fields.netPct.value, null, k);
      for (const k in sold.s.trades[0]) assert.doesNotMatch(over(k).trade.receipt?.text ?? '', /null|undefined|NaN/, k);
      for (const k in s) { n++; expected(cut(s, k), f); }
      for (const k in f) { n++; expected(s, cut(f, k)); }
    }
    return `${n} publications with one thing left out: no stop, no figure made from the rest`;
  },
  waits() {
    let n = 0;
    for (const day in TRADES) TRADES[day].forEach((t, i) => {
      const spot = +/(?:back \d+ % to|^spot) ([\d.]+)/.exec(t.why)?.[1], used = TRADES[day].slice(0, i).filter(x => x.src === 'spot_orb45').map(x => x.rr), {pb, orb} = t;     // the price is written to one decimal
      if (pb) { const early = t.t_in - 900, late = t.t_in - 60, up = pb.d > 0, f = (pb.ext_px - spot) * pb.d / pb.rng; near(f, pb.f, .0011, 'share of the move given back');
        const [w] = nearSignal(spot, t.t_in, {pullback: {hi: up ? pb.ext_px : pb.origin, lo: up ? pb.origin : pb.ext_px, tHi: up ? late : early, tLo: up ? early : late, back: pb.pbx}}, day);
        assert.equal(w.side, t.rr); assert.ok(w.points < .1, `${w.points} points away at a purchase`); n++; }
      if (orb) { const w = nearSignal(spot, t.t_in, {openingRange: {hi: orb.or_hi, lo: orb.or_lo, used}}, day).find(x => x.side === t.rr); assert.equal(w.points, 0); n++; }
    });
    assert.equal(n, 7);
    const day = '2026-12-24', at = h => Date.parse(`${day}T${h}+05:30`) / 1000, W = (h, spot, pullback, openingRange) => nearSignal(spot, at(h), {pullback, openingRange}, day);
    const c = W('10:45:00', 25328, {hi: 25391.5, lo: 25314.5, tHi: at('10:20:00'), tLo: at('10:40:00'), back: 25330}, {hi: 25493, lo: 25377.2, used: ['PE']});
    assert.deepEqual([c[0].side, c[0].points, c[0].zone.map(Math.round), c[1].side, c[1].points, c[1].used, c.length], ['PE', 25, [25353, 25375], 'CE', 165, 'PUT', 2]);
    const d = W('12:20:00', 25330, {hi: 25344, lo: 25300, tHi: at('12:10:00'), tLo: at('12:00:00'), back: 25330})[0]; assert.deepEqual([d.kind, d.moved, d.needs, d.points], ['move', 44, 60, 16]);
    assert.deepEqual(W('14:50:00', 25300, null, null).map(x => x.kind), ['done', 'done']); assert.equal(expected(base(day, at('10:45:00'))).trade.waits[0].kind, null);
    // 22 Dec was an expiry day: all eight Pullback purchases of that day were made by the other rule (ep_type SPOT-RETEST)
    const x = '2026-12-22', T = Date.parse(x + 'T10:45:00+05:30') / 1000, e = expected({...base(x, T), w0: x, spot: 25328, entry_window: '09:16-15:30'}, {pullback: {hi: 25391.5, lo: 25314.5, tHi: T - 1500, tLo: T - 300, back: 25330}});
    assert.deepEqual([e.trade.waits[0].kind, e.trade.buysUntil, e.fields.buysUntil.choices], [null, '14:45', undefined]);     // the entry window says 15:30, the choice of the contract stops at 14:45
    const l = Date.parse(x + 'T14:50:00+05:30') / 1000; assert.deepEqual(expected({...base(x, l), w0: x, spot: 25328}).trade.waits.map(w => w.kind), ['done', 'done']);
    // the engine's own distances, as it publishes them since 25 Dec (made-up numbers): taken over, and checked against mine
    const told = [{src: 'apex_edge', side: 'PE', kind: 'zone', points: 25, used: false}, {src: 'spot_orb45', side: 'CE', kind: 'level', points: 160, used: false}], s = {...base(day, at('10:45:00')), spot: 25328, voice: {t: at('10:45:00'), waits: told}};
    assert.deepEqual(expected(s).trade.waits.map(w => [w.src, w.side, w.points, w.from]), [['apex_edge', 'PE', 25, 'voice.waits'], ['spot_orb45', 'CE', 160, 'voice.waits']]);
    assert.equal(expected(s, {openingRange: {hi: 25493, lo: 25377.2, used: ['PE']}}).checks.length, 1);
    return `${n} purchases sit at zero points; 25 and 165 points at 10:45, 44 of 60 at 12:20, both finished at 14:50; expiry day and missing numbers give no distance; a wrong published distance is caught`;
  },

  // The rarer sales: one recorded trade with one thing changed, and every exit reason that any book wrote on the two days.
  sales() {
    const [t] = TRADES['2026-12-24'].slice(1, 2), day = '2026-12-24', say = (x, more = {}) => expected({...base(day, t.t_out + 1), trades: [{...t, ...x}], ...more});
    const a = say({fill_out: 'ltp', unpriced: true}); assert.deepEqual([a.trade.netRs, a.trade.today.rs, a.trade.today.won, a.trade.receipt.text], [t.net_rs, t.net_rs, 1, 'SOLD +₹13,338 · Opening range 25450 PUT · profit lock · 27 min · unpriced']);
    const b = say({net_rs: null}); assert.deepEqual([b.trade.netRs, b.trade.netPct, b.trade.today.rs, b.trade.receipt.text.slice(0, 8)], [null, null, null, 'SOLD — ·']);
    const many = say({}, {trades: Array(25).fill(t), book: {acct: {day_rs: 5, wins: 9, losses: 21}}}); assert.deepEqual([many.trade.today.rs, many.trade.today.won, many.trade.today.lost], [5, 9, 21]);
    const words = {}; let n = 0;
    for (const d in TRADES) for (const book of Object.values(DAYS[d])) for (const x of book?.trades || []) { const w = say({reason: x.reason}).trade.receipt.detail.reason, k = /^[A-Z_]+/.exec(x.reason)?.[0]; assert.ok(!words[k] || words[k] === w); words[k] = w; n++; }
    return `an unpriced leg keeps the account's money, a lost result shows a dash, 25 trades use the account's count; ${n} recorded sales of all books: ${Object.entries(words).map(x => x.join(' = ')).join(', ')}`;
  },

  // The list of figures: every cell filled, every name known to the calculator, and its samples equal to the recorded second they name.
  csv() {
    const text = fs.readFileSync(path.join(UI, 'check/first_screen_figures.csv'), 'utf8').replace(/^\ufeff/, ''), all = [[]]; let cell = '', open = false;
    for (let i = 0; i < text.length; i++) { const c = text[i];
      if (open) { if (c !== '"') cell += c; else if (text[i + 1] === '"') { cell += c; i++; } else open = false; }
      else if (c === '"') open = true; else if (c === ',' || c === '\n') { all.at(-1).push(cell.replace(/\r$/, '')); cell = ''; if (c === '\n') all.push([]); } else cell += c; }
    const list = all.slice(1).filter(r => r.length), at = Date.parse('2026-12-24T10:14:00+05:30') / 1000; let e = null, memory = null, names = 0;
    for (const {s, f} of tape('orb', at - 3, at)) { e = expected(s, f, null, memory); memory = e.memory; }
    assert.equal(e.state, 'LIVE'); const v = k => e.fields[k].value, inr = k => rupees(v(k), false), whole = x => rupees(x, false).slice(1), nifty = role => e.stops.find(x => x.kind === 'nifty' && x.role === role).level, mins = x => `${Math.floor(x / 60)}m ${Math.floor(x % 60)}s`;
    const same = {Nifty: `Nifty ${whole(v('spot'))}`, 'Nifty today': rupees(v('spotMove')).replace('₹', ''), VIX: `VIX ${v('vix').toFixed(1)}`, Today: `TODAY ${rupees(v('todayRs'))}`, Capital: `CAPITAL ${inr('capital')}`, 'Buying ends': `BUYS UNTIL ${v('buysUntil')}`,
      'Book name, complete': v('book'), Contract: `${v('strike')} ${v('side')}`, Size: `${v('lots')} lots · ${v('units')} units`, 'Money in': `${inr('moneyIn')} in`, 'Profit now': `PROFIT NOW ${rupees(v('netRs'))}`, 'Profit in percent': `profit +${v('netPct').toFixed(1)} %`,
      'Best so far': `best ${rupees(v('bestRs'))}`, 'Bar: stop': `STOP ${v('stop').toFixed(2)}`, 'Nifty stop': `Nifty ${whole(nifty('stop'))}`, 'Bar: paid': `PAID ${v('paid').toFixed(2)}`, 'Bar: now': `NOW ${v('now').toFixed(2)}`, 'Bar: target': `TARGET ${v('target').toFixed(2)} = Nifty ${whole(v('targetLevel'))}`,
      'If sold now': `Net if sold ${v('saleApprox') ? '~' : ''}${rupees(v('saleNet'))}`, 'Units covered': `${v('saleUnits')}/${v('units')} units`, 'Cost in and out': `Cost to get in and out: ${inr('costRs')} | at least ${inr('costRs')}`, 'The same in Nifty points': `Nifty +${v('costPoints').toFixed(1)} pts`,
      Held: `Held ${mins(v('heldS'))}`, 'Leaves in': `leaves in ${Math.floor(v('leavesInS') / 3600)}h ${Math.floor(v('leavesInS') / 60) % 60}m`, 'Today, won and lost': `TODAY ${rupees(v('todayRs'))} · ${v('wonToday')} won ${v('lostToday')} lost`, 'Won before': `WON BEFORE ${v('wonBefore')}`, 'Waiting costs': `WAITING COSTS ${inr('waitingRs')} a minute`,
      Answered: `${v('answered')} of ${v('possible')} answered; flat: 5 of 6 answered`, 'Total score': `TOTAL ${rupees(v('printed')).replace('₹', '')}`,
      'Last trade': `LAST TRADE ${rupees(v('lastRs'))}`, 'Cash ready': `CASH READY ${inr('capital')}`};
    const by = Object.fromEntries(list.map(r => [r[3], r])), tile = r => { const m = /([+−]?)(\d+)$/.exec(r[4]); return m ? (m[1] === '−' ? -1 : 1) * m[2] : null; };
    for (const r of list) {
      assert.equal(r.length, 13, r[3]); assert.ok(r.every(c => c.trim() && !/^[=+@-]/.test(c)), `${r[3]}: an empty cell, or one a spreadsheet would read as a formula`);
      if (r[10] !== 'not worked out there') for (const n of r[10].split(', ')) { names++; const root = n.replace(/ \(.*/, '').split(/[.[]/); assert.ok(root[0] in e.fields || (root[0] === 'trade' ? root[1] in e.trade : root[0] in e), `${n} is not in the calculator`); }
      const no = /^rows\[(\d)\]$/.exec(r[10]); if (no) assert.deepEqual([e.rows[no[1]].name, e.rows[no[1]].points], [r[3], tile(r)], 'a sample tile');
    }
    for (const k in same) assert.equal(by[k]?.[4], same[k], k);
    const nine = list.filter(r => /^rows\[\d\]$/.test(r[10])).map(tile), sum = nine.reduce((a, b) => a + (b ?? 0), 0); assert.deepEqual([nine.length, sum, nine.filter(x => x !== null).length], [9, tile(by['Total score']), parseInt(by.Answered[4])]);
    const receipts = expected({...base('2026-12-24', TRADES['2026-12-24'][1].t_out + 1), trades: TRADES['2026-12-24'].slice(0, 2).reverse()}).tradesToday; assert.deepEqual([by.Receipt[4], by["Today's trades, one line each"][4]], [receipts[1].text, receipts[0].line]);
    return `${list.length} rows, no empty cell, ${names} names known to the calculator, ${Object.keys(same).length + 2} samples equal to the record, the nine sample tiles add up to ${sum}; ${list.filter(r => r[12] !== 'yes').length} rows with an open point`;
  }
};

// One day of data/evidence: the saved calls, the sale of the whole position at every held second, and the size of a candidate while flat.
// The seconds of a purchase or sale are left out of the last one: the saved row then still has the cash of before it.
async function evidence(day) {
  const list = TRADES[day], calls = new Map(), stages = new Map(); let n = 0, sale = 0, worst = 0, flat = 0, same = 0;
  for await (const l of lines(`data/evidence/${day}.jsonl`)) {
    n++; const i = l.indexOf('"heldExit":{'), at = +/"at":([0-9.]+)/.exec(l)[1];
    if (l.includes('"stages":') && l.includes('"call":')) for (const [id, st] of JSON.parse(l).stages) { stages.set(id, {...stages.get(id), ...st}); for (const k in st) if (st[k]?.call) calls.set(id + k + st[k].at, {k, ...st[k]}); }
    if (i >= 0) { const e = JSON.parse(/\{[^}]*\}/.exec(l.slice(i + 11))[0]), t = list.find(q => e.contract === `${q.strike}|${q.rr}` && at >= q.t_in - 1 && at <= q.t_out + 1);
      if (e.netRs === null) continue;
      assert.ok(t); const d = Math.abs(netAt(e.bidSweep, e.units, t.fill_entry, t.buy_fee) - e.netRs); worst = Math.max(worst, d); sale++;
      assert.ok(d <= .0005 * e.units + .01, `sale at ${clock(at)}`);      // the file keeps the average price to three decimals
    } else if (n % 40 === 0 && l.includes('"prices":') && !list.some(q => at >= q.t_in - 3 && at <= q.t_out + 3)) {
      const cash = [...list].reverse().find(q => q.t_out < at)?.capital_after ?? 100000;
      for (const [, units, buyAt] of JSON.parse(l).prices || []) if (units && buyAt) { flat++; const more = (units - allIn(cash, buyAt)) / 65;
        assert.ok(more === 0 || more === 1, `size of a candidate at ${clock(at)}: saved ${units}, the account can pay for ${units - 65 * more}`); same += 1 - more; } }      // the old page sized a candidate at the best offer and without the purchase charge
  }
  for (const {call: c, net, coverage, k, clock: h} of calls.values()) {
    const v = ROWS.map(([id]) => c.x[id] ?? null), t = total(v), p = printed(t), q = points(v, p.value);
    near(t, c.total, .0501, `saved call ${h} ${k}`); assert.equal(v.filter(x => x !== null).length, c.n); assert.equal(bucket(t, c.n), c.b);
    near(net / coverage, c.x.evidence, .00051, 'six-row reading'); assert.equal(q.reduce((a, b) => a + (b ?? 0), 0), p.value);
  }
  assert.ok(flat > 300 && same < flat, `${flat} saved sizes of a candidate`);
  const saved = list.map(q => expected({...base(day, q.t_in + 5), pos: {key: q.key, t_in: q.t_in, src: q.src, strike: q.strike, rr: q.rr, qty: q.qty, lots: q.lots, expiry: '2026-12-29'}}, {observer: {journal: {stages: [...stages]}}}).fields.atPurchaseSaved.value);
  const bought = [...calls].filter(([id, c]) => c.k === 'fill').map(([, c]) => { const v = ROWS.map(([id]) => c.call.x[id] ?? null), t = total(v), p = printed(t).value; return {at: c.at, saved: c.call.total, t: t.toFixed(3), p, n: c.call.n, word: {take: 'HOLD', away: 'AGAINST', cheaper: 'SPLIT', none: 'TOO FEW ANSWERS'}[bucket(t, c.call.n)], points: points(v, p).map(x => x ?? '–').join(' ')}; }).sort((a, b) => a.at - b.at);
  if (day === '2026-12-24') assert.deepEqual(bought.map(x => x.saved), [-39.6, 51.2, 39.1, -38.5], 'the four calls saved at the purchase'), assert.deepEqual(saved, [-39.6, 51.2, 39.1, -38.5], 'found again by contract and purchase time');
  return `${n} records: ${calls.size} saved calls (at the purchases: ${bought.map(x => `${clock(x.at)} saved ${x.saved}, average ${x.t}, printed ${x.p} ${x.word} ${x.n} of 9 = ${x.points}`).join('; ') || 'none'}), ${sale} sale results (largest difference Rs ${worst.toFixed(2)}), size of a candidate: ${flat} saved, in ${flat - same} of them the old page has one lot more than the account can pay for`;
}

// The test server's publications around one trade: 15 s before to 60 s after the purchase, 60 s before to 65 s after the sale.
function rig(name) {
  const t = TRADES['2026-12-24'][['apex', 'orb', 'loss', 'ce'].indexOf(name)], parted = new Map(), seen = [], bad = new Set(), left = new Set(); let memory = null, n = 0, deep = 0, above = 0, gap = 0, few = 0, paused = 0, last = null, finalNet = null, most = 0, least = 9;
  const spans = [[t.t_in - 15, t.t_in + 60], [t.t_out - 60, t.t_out + 65]];
  for (const [from, to] of spans) for (const {t: at, s, f} of tape(name, from, to)) {
    const e = expected(s, f, null, memory), T = e.trade; memory = e.memory; n++; last = {s, f, at};
    if (seen.at(-1) !== e.status) seen.push(e.status);
    e.checks.forEach(x => bad.add(x)); e.unsettled.forEach(u => left.add(u.field));
    for (const [k, x] of Object.entries(e.fields)) { assert.ok('state' in x && 'ageMs' in x, k); if (x.value === null) assert.ok(x.why, `${k} is empty without a reason (${e.status})`); assert.equal(x.settled, x.state !== null && !e.unsettled.some(u => u.field === k), k); }
    if (e.status === 'held') {
      const o = original(s, {...f.six, strike: t.strike, side: t.rr}, {agree: f.agree, card: f.trade_card, side: f.side_watch, hold: f.premium_hold, lab: f.forecast_lab}), exe = s.forecast?.rows?.find(r => r.tag === 'exe' && r.side === t.rr)?.strike;
      if (e.fields.total.value === null || e.fields.total.ageMs > e.ageMs) { assert.ok(e.state !== 'LIVE' || expected(s, f).fields.answered.value < RULES.score.min, 'an old total is kept only in a pause or when under three readings answer'); if (e.state === 'LIVE') few++; else paused++; }
      else { most = Math.max(most, e.fields.answered.value); least = Math.min(least, e.fields.answered.value);
        for (const x of e.rows) if (x.value !== (o.x[x.id] ?? null)) {
          const why = x.id === 'forecast' && exe !== t.strike ? `the old page read the forecast of the ${exe ?? 'missing'} option` : x.value === null ? `${x.id}: ${x.why.replace(/^\d+ s old/, 'too old')}` : null;
          if (why) parted.set(why, (parted.get(why) || 0) + 1); else near(x.value, o.x[x.id] ?? 9, 1e-9, x.id); } }
      assert.deepEqual([T.strike, T.side, T.units, T.lots, T.paid, T.fill], [t.strike, t.rr, t.qty, t.lots, t.fill_entry, t.t_in]);
      near(T.netRs, (s.pos.last - t.fill_entry) * t.qty - t.buy_fee, 1e-6, 'account profit'); near(T.stop, Math.max(t.entry * .9, s.pos.lock_floor ?? 0), 1e-6, 'nearest stop');
      if (e.sale.depth?.net != null) { deep++; if (e.sale.depth.net > T.netRs) above++; gap = Math.max(gap, Math.abs(e.sale.depth.average - s.pos.last)); }
    }
    if (e.status === 'sold' && at > t.t_out) { assert.equal(T.netRs, t.net_rs); finalNet = T.netRs; }
  }
  assert.equal(finalNet, t.net_rs); assert.deepEqual([...bad], []);
  const c = expected({...last.s, phase: 'CLOSED', pos: null, pos_pending: null}, last.f, null, memory); assert.deepEqual([c.status, c.state, c.trade.netRs], ['closed', 'NOT NOW', t.net_rs]);
  const p = expected({...last.s, pos: null, pos_pending: {key: t.key, time: clock(last.at - 4), why: 'x', book: t.src}}, last.f); assert.deepEqual([p.status, p.trade.strike, p.trade.side, p.trade.units, Math.floor(p.fields.buyingS.value)], ['pending', t.strike, t.rr, null, 4]);
  return `${n} publications (${seen.join(' > ')}, then pending and closed made from the last one), ${deep} with a full sale from the five bids (${above} above the profit at the last price, at most Rs ${gap.toFixed(2)} a unit apart); ${least} to ${most} of 9 readings answered; parted from the original score: ${[...parted].map(x => x.join(' x ')).join(', ') || 'never'}; ${few} with under three answers, ${paused} in a pause of the data guard; not settled: ${[...left].join('; ')}`;
}

// Every publication of the four recordings: nothing may fail, no figure may lack its reason, and what the card must have said.
function sweep(which) {
  const [name, part] = which.split(':'), [k, of] = (part || '1/1').split('/').map(Number), H = JSON.parse(fs.readFileSync(path.join(UI, 'rig/tape', name, 'head.json'), 'utf8')).minutes, a0 = H[0][0], z0 = H.at(-1)[0] + 60, from = a0 + (z0 - a0) * (k - 1) / of, to = a0 + (z0 - a0) * k / of;
  const t = TRADES['2026-12-24'][['apex', 'orb', 'loss', 'ce'].indexOf(name)], out = [], say = [], bad = new Set(), kinds = []; let memory = null, n = 0, was = null, lit = null, held = 0, low = null, high = null, short = 0, read = 0, stale = 0, slow = null, calm = [], raw = null, said = null, flips = 0, words = [], tops = [101, -101], few = 0, lights = 0;
  for (const {t: at, s, f} of tape(name, from, to)) {
    const e = expected(s, f, null, memory), T = e.trade, F = e.fields; memory = e.memory; n++; e.checks.forEach(x => bad.add(x));
    for (const [k, x] of Object.entries(F)) if (x.value === null) assert.ok(x.why, `${k} is empty without a reason (${e.status})`);
    assert.equal(e.rows.length, 9); if (F.printed.value !== null) assert.equal(e.rows.reduce((a, x) => a + (x.points ?? 0), 0), F.printed.value);
    if (e.status !== was) { say.push(`${clock(at)} ${e.status}`); was = e.status; }
    if (e.status !== 'held') continue;
    held++; if (!low || T.netRs < low[0]) low = [T.netRs, at]; if (!high || T.netRs > high[0]) high = [T.netRs, at]; if (T.state !== 'LIVE') stale++;
    if (F.answered.value < RULES.score.min) few++; if (F.printed.value !== null) tops = [Math.min(tops[0], F.printed.value), Math.max(tops[1], F.printed.value)];
    if (F.wordRaw.value !== raw) { if (raw !== null) flips++; raw = F.wordRaw.value; } if (F.word.value !== said) { said = F.word.value; words.push(`${clock(at)} ${said ?? 'none'}`); }
    if (T.near) lights++;
    if (T.near !== lit) { out.push(`${clock(at)} ${T.near || 'off'}`); lit = T.near; }
    if (F.nearSteady.value !== slow) { slow = F.nearSteady.value; calm.push(`${clock(at)} ${slow || 'off'}`); }
    if (kinds.at(-1)?.[0] !== T.stopKind) kinds.push([T.stopKind, clock(at), T.stop]);
    if (F.saleUnits.value !== null) { read++; if (F.saleNet.value === null) short++; }
  }
  if (which === 'loss') assert.deepEqual([held, out.length, calm.length, lights], [472, 9, 3, 319], 'the near mark, as voice.py itself gave it for the same 472 publications (compared once on 25 Dec)');
  assert.deepEqual([...bad], []); if (!held) return `${clock(from)} to ${clock(to)}: ${n} publications, no trade held: ${say.join(', ')}`;
  return `${clock(from)} to ${clock(to)}: ${n} publications, ${held} of them held (${stale} with an old price): ${say.join(', ')}; the near mark changes ${out.length} times (${out.slice(0, 4).join(', ')}${out.length > 4 ? ' …' : ''}), with the 10 s wait ${calm.length} times (${calm.slice(0, 8).join(', ')}); nearest stop ${kinds.slice(0, 5).map(k => `${k[0]} ${k[2]?.toFixed(2)} from ${k[1]}`).join(', ')}; profit from ${Math.round(low[0])} at ${clock(low[1])} to ${Math.round(high[0])} at ${clock(high[1])}; full sale readable in ${read - short} of ${read} readings; total from ${tops[0]} to ${tops[1]}, ${few} with under three answers; the word: ${words.slice(0, 12).join(', ')}${words.length > 12 ? ` and ${words.length - 12} more` : ''} (${flips} changes without the steadying)`;
}

// Everything the calculator gives for one recorded second.
function show(which) {
  const [name, time, start] = which.split('@'), sec = x => Date.parse(`2026-12-24T${x}+05:30`) / 1000, at = sec(time); let e = null, memory = null;
  for (const {s, f} of tape(name, start ? sec(start) : at - 75, at)) { e = expected(s, f, null, memory); memory = e.memory; }
  assert.ok(e, 'this recording has nothing at that time');
  const line = ([k, x]) => `${k.padEnd(18)} ${x.value === null ? `–  (${x.why})` : `${JSON.stringify(x.value)} ${x.unit ?? ''}`}  ${x.state ?? 'NOT SETTLED'}${x.ageMs ? ` ${x.ageMs} ms` : ''}${x.settled ? '' : '  open: ' + JSON.stringify(x.choices ?? null)}`;
  return [`${name} at ${time}, ${e.state}`, ...Object.entries(e.fields).map(line), ...e.rows.map(r => `${r.name.padEnd(18)} ${r.points ?? '–'}  ${r.state}${r.why ? `  (${r.why})` : ''}`), ...e.waits.map(w => `waits: ${JSON.stringify(w)}`), ...e.unsettled.map(u => `not settled: ${u.field}: ${u.why}`)].join('\n');
}

const want = process.argv.slice(2), run = want.length ? want : Object.keys(PARTS);
for (const part of run) {
  const from = Date.now(), day = {evidence23: '2026-12-23', evidence24: '2026-12-24'}[part];
  console.log(`ok ${part}: ${day ? await evidence(day) : ['apex', 'orb', 'loss', 'ce'].includes(part) ? rig(part) : part.startsWith('sweep-') ? sweep(part.slice(6)) : part.startsWith('show-') ? show(part.slice(5)) : await PARTS[part]()} (${((Date.now() - from) / 1000).toFixed(1)} s)`);
}
