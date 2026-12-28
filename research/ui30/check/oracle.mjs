// oracle.mjs (25 Dec 2026)
// What the first screen must show, worked out a second time WITHOUT looking at the page's code, so the page can be
// checked against something its builders did not write.
//
//   import {expected} from './oracle.mjs';
//   const e = expected(state, files, nowMs, memory);      // pure: keep e.memory and hand it back with the next message
//
//   state   one publication, as /api/state or /ws/state sends it
//   files   what the page reads beside it, each optional:
//           nifty_breadth, agree, trade_card, side_watch, premium_hold, forecast_lab   (the /static/live/*.json files)
//           observer     data/evidence/current.json (sale of the whole position, six-row score, and the total it saved at the purchase)
//           six          {net, coverage, at, strike, side}, or a list of them: the six-row score, if no observer is given
//           names        book_names.json (loaded by itself in node)
//           selected     {strike, side}: the contract on the card while flat (which one to show is not settled anywhere)
//           pullback     {hi, lo, tHi, tLo, back, resting, traded} and openingRange {hi, lo, used:['CE','PE']}: see nearSignal().
//                        Left out: the engine's own voice.waits are taken over. Handed in: they are checked against it
//   nowMs   the page's clock in milliseconds, on the gateway's clock. Left out: the moment of the publication
//
// Every value is {value, unit, ageMs, state, from, why, settled, choices}. A value is null when it is missing (why) or when
// no source gives a rule for it (state null, settled false, why). Nothing here is guessed. Where ONE source does give a rule but
// BUILD.md leaves room for another, the figure is given with settled false and the other readings of it in `choices`: a page
// that shows one of those is not wrong. Every open point is also one line in `unsettled` ({field, why, choices, given}).
// States: LIVE, WAITING, OLD, PAUSED, NOT NOW as BUILD.md names them, and FINAL for a booked figure, which does not age and
// needs no label on the page. FAILED is never expected: it means the page itself broke.
// The rules come from: BUILD.md, docs/188, agents/05 06 09 13 18, doc194/02 03 04 05 06 10 12 13, the ORIGINAL
// insight-model.js (static_before) and apex/engine paper.py, truefill.py, summit_entry.py, voice.py.

export const RULES = Object.freeze({
  lot: 65, slice: 1755,                                                 // config.LOT_SIZE, FREEZE_QTY (published: slice_limit)
  charge: Object.freeze({order: 20, service: .0003563, tax: 1.18, buy: .00003, sell: .0015}),    // summit_entry.fees()
  topTolerance: .011, quoteAge: 5,                                      // summit_entry.sweep(), fresh(); EXIT_QUOTE_STALE_S
  lag: 5, silence: 5, old: 60,                                          // validLag; doc194/05; BUILD "after 60 s without data"
  near: .04, nearWait: 10, nearClock: 300,                              // voice.py _hold(): 4 % of the rule's entry, 10 s, 5 minutes
  sold: 60,                                                             // doc194/12 and agents/13: receipt shown 60 s today
  tradesSent: 25,                                                       // engine_main publishes the last 25 trades, newest first
  buysUntil: '14:45',                                                   // config pb_entry_end of BOTH live books; on an expiry day also ZERO_DTE_NO_ENTRY (paper.choose_contract)
  pullback: Object.freeze({window: 2700, range: 60, zone: [.50, .78], slack: .02, settle: 30}),  // paper.evaluate_pullback
  openingRange: Object.freeze({start: '09:15', seconds: 2700}),         // paper.evaluate_orb, config.OR_WINDOW_S
  score: Object.freeze({take: 20, away: -20, min: 3, covered: 25, forecast: .25, desks: 3, half: .5, thin: .05, still: 3}),
  word: Object.freeze({past: 5, wait: 10, kept: 5}),                    // doc194/05; CALL.hold_s
  sale: Object.freeze({fresh: 3, keep: 10}),                            // doc194/06
  lean: Object.freeze({slight: .15, clear: .35}),                       // doc194/04 item 3
  // How old a reading may be and still count, in seconds (doc194/04 table, doc194/03). `six` is my own tolerance for a
  // score handed in from the observer: the page works it out from the same second, so it has no limit of its own.
  age: Object.freeze({forecast: 5, conditions: 5, sidenow: 5, sidewatch: 150, premium: 180, card: 12, desks: 180, lab: 10, six: 5}),
  soldBooksCount: true                                                  // BUILD's switch SOLD_BOOKS_COUNT: true is today's way; leaving sold books out waits for the owner
});

// The nine counted readings, always this order. All weights are 1 (original CALL.weights; winchance and reach are 0).
export const ROWS = Object.freeze([
  ['evidence', 'Market evidence', false], ['forecast', 'Option forecast', false], ['conditions', 'Market push', true],
  ['sidenow', 'Day direction', false], ['books', 'Other books', true], ['sidewatch', 'Option chart', false],
  ['premium', 'Option holding up', false], ['desks', 'Past patterns', true], ['lab', 'Next 2 minutes', false]]);   // agents/05 names

let NAMES = null;
try {
  const {readFileSync} = await import('node:fs');
  NAMES = JSON.parse(readFileSync(new URL('../agents/06_work/book_names.json', import.meta.url), 'utf8'));
} catch { /* a browser, or the file moved: hand it in as files.names */ }

const num = x => typeof x === 'number' && Number.isFinite(x);
const clamp = x => Math.max(-1, Math.min(1, x));
const tidy = x => Math.round(x * 1e9) / 1e9 + 0;                        // removes 19.999999999999996 and minus zero
const clock = (day, hms) => /^\d\d:\d\d(:\d\d)?$/.test(hms || '') && day ?
  Date.parse(`${day}T${hms.length === 5 ? hms + ':00' : hms}+05:30`) / 1000 : null;
const hms = t => num(t) ? new Date((t + 19800) * 1000).toISOString().slice(11, 19) : null;
const word = side => side === 'CE' ? 'CALL' : side === 'PE' ? 'PUT' : null;
const splitKey = key => { const p = String(key || '').split('|');       // NIFTY|OPT|2026-12-29|25450|PE
  return p.length === 5 ? {expiry: p[2], strike: Number(p[3]), side: p[4]} : null; };
export const rupees = (x, sign = true) => {                             // +₹1,18,631 and −₹13,464
  if (!num(x)) return null;
  const n = Math.round(Math.abs(x)), s = String(n), head = s.slice(0, -3), tail = s.slice(-3);
  return (x < 0 && n ? '−' : sign && n ? '+' : '') + '₹' + (head ? head.replace(/\B(?=(\d\d)+$)/g, ',') + ',' : '') + tail;
};
const signed = n => n > 0 ? '+' + n : n < 0 ? '−' + -n : '0';

// ---------------------------------------------------------------- money

// Charges on one order (summit_entry.fees): Rs 20 for each slice and 0.03563 % of the value, both with 18 % tax on top,
// then 0.003 % on a purchase or 0.15 % on a sale.
export function charge(units, value, buying, slice = RULES.slice) {
  const c = RULES.charge;
  return c.tax * (c.order * Math.ceil(units / slice) + value * c.service) + value * (buying ? c.buy : c.sell);
}

// Walks `want` units through up to five price levels [[price, units], …] the way the account's own fills do
// (summit_entry.sweep). null: these levels cannot be read, or belong to another moment than the top quote.
export function walk(levels, want, buying, top, topUnits) {
  if (!Array.isArray(levels) || !levels.length || !(want > 0)) return null;
  let left = want, value = 0, last = null, used = 0;
  for (const [price, size] of levels.slice(0, 5)) {
    if (!num(price) || price <= 0 || !Number.isInteger(size) || size < 1) return null;
    let here = size;
    if (last === null) {
      if (num(top) && Math.abs(price - top) > RULES.topTolerance) return null;
      if (topUnits != null) { if (!Number.isInteger(topUnits) || topUnits < 1) return null; here = Math.min(size, topUnits); }
    } else if (buying ? price <= last : price >= last) return null;
    const take = Math.min(left, here);
    value += take * price; left -= take; used++; last = price;
    if (!left) break;
  }
  return {units: want - left, value, average: value / (want - left), levels: used};
}

// The account's money if all `units` were sold at an average price: sale less its charge, less what was paid and its charge.
export function netAt(price, units, paid, buyFee, slice) {
  const value = price * units;
  return value - charge(units, value, false, slice) - (paid * units + buyFee);
}

// What it costs to buy and sell the whole quantity now if nothing moves (doc194/13 section 6).
export function costInOut({units, bids, asks, bid, ask, bidUnits, askUnits, delta, slice}) {
  if (!(units > 0) || !num(bid) || !num(ask) || !(0 < bid && bid <= ask)) return null;
  const inn = walk(asks, units, true, ask, askUnits), out = walk(bids, units, false, bid, bidUnits);
  const full = inn?.units === units && out?.units === units;
  const buyAt = full ? inn.average : ask, sellAt = full ? out.average : bid;
  const rs = units * (buyAt - sellAt) + charge(units, units * buyAt, true, slice) + charge(units, units * sellAt, false, slice);
  return {rs, points: num(delta) && delta ? rs / (units * Math.abs(delta)) : null, atLeast: !full, buyAt, sellAt, units};
}

// The largest whole-lot order the cash can pay for, purchase charge included (truefill._afford). With the five offers handed in it
// shrinks when the order would eat into dearer ones (summit_entry.funded_buy); offers that are too few never make it smaller.
export function allIn(cash, price, slice, asks, topUnits) {
  if (!(cash > 0) || !(price > 0)) return 0;
  const paise = Math.round(price * 100), whole = Math.abs(price * 100 - paise) < 1e-6, pays = (q, value) => value + charge(q, value, true, slice) <= cash + 1e-8;
  let q = RULES.lot * (whole ? Math.floor(Math.round(cash * 100) / (paise * RULES.lot)) : Math.floor(cash / (price * RULES.lot)));
  while (q > 0 && !pays(q, q * price)) q -= RULES.lot;
  if (walk(asks, q, true, price, topUnits)?.units !== q) return q;
  while (q > 0 && !pays(q, walk(asks, q, true, price, topUnits).value)) q -= RULES.lot;
  return q;
}

// ---------------------------------------------------------------- the exits

// Every price that would sell the trade, and how far each is, in rupees of the option and in Nifty points.
// The exit "really nearest" is the smallest distance in rupees of the option: a Nifty level is turned into option rupees
// with the option's delta (0.5 when it is not published), exactly as voice.py does before it says CLOSE TO EXIT.
export function exits(pos, spot) {
  const up = pos.rr === 'CE' ? 1 : -1, price = pos.last, sure = num(pos.g?.delta) && pos.g.delta !== 0;
  const delta = sure ? Math.abs(pos.g.delta) : .5, list = [];
  const option = (role, kind, at, from) => { if (num(at) && at > 0 && num(price))
    list.push({role, kind, price: tidy(at), level: null, rupees: tidy(role === 'target' ? at - price : price - at),
      points: tidy((role === 'target' ? at - price : price - at) / delta), from}); };
  const nifty = (role, at, from) => { if (num(at) && at > 0 && num(spot)) {
    const points = role === 'target' ? (at - spot) * up : (spot - at) * up;
    list.push({role, kind: 'nifty', price: num(price) ? tidy(price + (role === 'target' ? 1 : -1) * points * delta) : null,
      level: at, rupees: tidy(points * delta), points: tidy(points), from}); } };
  for (const f of ['premium_stop_pct', 'hard_stop_pct']) if (pos[f] > 0) option('stop', 'option', pos.entry * (1 - pos[f] / 100), 'pos.entry, pos.' + f);
  if (pos.lock_armed && num(pos.lock_floor)) option('stop', 'floor', pos.lock_floor, 'pos.lock_floor');
  if (pos.on_spot) nifty('stop', pos.stop_spot, 'pos.stop_spot, spot, pos.g.delta');
  if (pos.premium_target_pct > 0) option('target', 'option', pos.entry * (1 + pos.premium_target_pct / 100), 'pos.entry, pos.premium_target_pct');
  if (pos.on_spot) nifty('target', pos.target_spot, 'pos.target_spot, spot, pos.g.delta');
  const nearest = role => list.filter(x => x.role === role).sort((a, b) => a.rupees - b.rupees)[0] || null;
  const stop = nearest('stop'), target = nearest('target'), limit = RULES.near * pos.entry;
  const close = [stop, target].filter(x => x && x.rupees <= limit + 1e-9).sort((a, b) => a.rupees - b.rupees)[0];
  return {list, stop, target, near: close ? close.role : null, limit, deltaAssumed: !sure};
}

// ---------------------------------------------------------------- the score

// One reading: value -1…+1 when it answered and counts, else null; `state` says why a tile has no answer.
function readings(s, files, who, held, pubS) {
  const today = String(s.now || '').slice(0, 10), out = {};
  const put = (id, value, at, limit, why) => {
    const age = num(at) ? pubS - at : null, late = num(limit) && (age === null || age > limit || age < -limit);
    out[id] = value == null || !num(value) ? {value: null, at, state: 'WAITING', why: why || 'no answer'} :
      late ? {value: null, at, state: 'OLD', late: clamp(value) + 0, why: age === null ? 'the reading has no time' : `${Math.round(age)} s old, limit ${limit} s`} :
        {value: clamp(value) + 0, at, state: 'LIVE', why: null};
  };
  const mine = t => t && held && String(t.key || '').startsWith(held.key) && t.t_in === held.t_in;      // the file is about THIS fill

  // 1 the six-row score over the points it could cover (original `evidence`: from 25 covered points)
  const six = [].concat(files.six || files.observer?.held || files.observer?.candidates || []).find(r => r && r.strike === who.strike && r.side === who.side);
  put('evidence', six && six.coverage >= RULES.score.covered && num(six.net) ? six.net / six.coverage : null, six?.at ?? null,
    six?.at == null ? null : RULES.age.six, six ? 'under 25 points covered' : 'the six-row score was not handed in for this contract');

  // 2 the forecast of exactly this strike, side and expiry (doc194/03; `near` is the extra list it asks the engine for)
  const f = s.forecast, same = [].concat(f?.rows || [], f?.near || []).filter(r => r && r.strike === who.strike && r.side === who.side);
  const row = f?.expiry === who.expiry ? same.find(r => num(r.up) && num(r.down)) : null;
  put('forecast', row ? (row.up - row.down) / RULES.score.forecast : null, f?.t ?? null, RULES.age.forecast,
    f?.expiry !== who.expiry ? 'the forecast is for another expiry' : 'no forecast for this exact option');

  // 3 market conditions: share of its marks that are with the trade, less those against it
  const marks = held ? s.voice?.hold?.cond?.readings : null;
  put('conditions', Array.isArray(marks) && marks.length ? marks.reduce((n, r) => n + Math.sign(r?.dir || 0), 0) / marks.length : null,
    s.voice?.t ?? null, RULES.age.conditions, 'no market reading in this publication');

  // 4 which side now: 4 of 4 is a full answer; no side is an answer of zero
  const n = s.voice?.now;
  put('sidenow', !n || typeof n !== 'object' ? null : n.side !== 'CE' && n.side !== 'PE' ? 0 :
    num(n.score) ? (n.side === who.side ? 1 : -1) * Math.min(4, Math.abs(n.score)) / 4 : null,
  s.voice?.t ?? null, RULES.age.sidenow, 'no direction reading in this publication');

  // 5 the other books: with less against, over both. No age limit, the file is written only when it changes (doc194/04)
  const g = files.agree, okBooks = held && g?.ok === true && g.day === today && mine(g.trade);
  const count = list => (Array.isArray(list) ? list : []).filter(b => RULES.soldBooksCount || b?.held === true).length;
  const with_ = okBooks ? count(g.agree) : 0, against = okBooks ? count(g.disagree) : 0;
  put('books', with_ + against ? (with_ - against) / (with_ + against) : null, g?.made ?? null, null,
    !g ? 'the file of the other books is missing' : okBooks ? 'no other book has picked a side' : 'the file belongs to another trade or day');

  // 6 the option chart
  const w = files.side_watch, okWatch = w?.ok === true && w.day === today && w.expiry === who.expiry;
  const chart = okWatch ? {clear: 1, away: -1, unsettled: 0}[who.side === 'CE' ? w.calls : w.puts] : null;
  put('sidewatch', chart ?? null, w?.made ?? null, RULES.age.sidewatch, okWatch ? 'waiting for the first full candle' : 'no file for this day and expiry');

  // 7 an option that held up: half an answer for its own side, half against for the other, zero for both, silent for none
  const h = files.premium_hold, okHold = h?.ok === true && h.day === today && (h.expiry == null || h.expiry === who.expiry) && Array.isArray(h.events);
  const live = okHold ? h.events.filter(e => e?.active) : [], own = live.some(e => e.side === who.side), other = live.some(e => e.side !== who.side);
  put('premium', own === other ? own ? 0 : null : (own ? 1 : -1) * RULES.score.half, h ? clock(h.day, h.t) : null, RULES.age.premium,
    okHold ? 'neither option is unusually dear' : 'no file for this day and expiry');

  // 8 the desks of the trade card: three more "fewer losers" than "more losers" is a full answer
  const c = files.trade_card, okCard = held && c?.ready === true && mine(c.trade) && Array.isArray(c.desks);
  const said = okCard ? c.desks.flatMap(d => d?.readings || []).map(r => r?.verdict) : [];
  const cardLate = okCard && !(num(c.made) && Math.abs(pubS - c.made) <= RULES.age.card);
  put('desks', said.length ? (said.filter(v => v === 'fewer').length - said.filter(v => v === 'more').length) / RULES.score.desks : null,
    cardLate ? c?.made ?? null : c ? clock(today, c.t) : null, cardLate ? RULES.age.card : RULES.age.desks,
    c && !okCard ? 'the file belongs to another trade, or is not ready' : 'no past-pattern check yet');

  // 9 the forecaster's own numbers: two minutes, or one near the close (doc194/04 item 3). Clear is 1, slight is a half
  const p = files.forecast_lab, step = p?.ok === true && !p.warm && !p.stale && Array.isArray(p.path) ?
    [120, 60].map(sec => p.path.find(x => x?.h === sec)).find(x => x && num(x.mu) && x.sd > 0) : null;
  const z = step ? step.mu / step.sd : null, size = z === null ? null : Math.abs(z) >= RULES.lean.clear ? 1 : Math.abs(z) >= RULES.lean.slight ? RULES.score.half : 0;
  put('lab', size === null ? null : (Math.sign(z) * (who.side === 'CE' ? 1 : -1) * size), p?.t ?? null, RULES.age.lab,
    !p ? 'the forecaster file is missing' : p.ok !== true ? 'the forecaster is not running' : p.warm ? 'the forecaster is warming up' : 'no two-minute numbers in the forecaster file');
  return out;
}

// The true total: 100 x the average of the readings that answered. A reading with no answer is left out, never a zero.
export function total(values) {
  const got = values.filter(num);
  return got.length ? tidy(100 * got.reduce((a, b) => a + b, 0) / got.length) : null;
}
export const bucket = (t, answered) => answered < RULES.score.min || !num(t) ? 'none' :
  t >= RULES.score.take ? 'take' : t <= RULES.score.away ? 'away' : 'cheaper';

// The whole number to print. It never reads ±20 while the total has not reached the line (agents/05).
// An exact half has two honest roundings: `also` holds the second.
export function printed(t) {
  if (!num(t)) return {value: null, also: null};
  const fix = n => Math.abs(t) < 20 && Math.abs(n) >= 20 ? 19 * Math.sign(n) : n;
  const low = Math.floor(t), half = Math.abs(t - low - .5) < 1e-9;
  if (!half) return {value: fix(Math.round(t)) + 0, also: null};
  const a = fix(low + 1) + 0, b = fix(low) + 0;
  return {value: a, also: a === b ? null : b};
}

// Whole points that add up exactly to the printed total (agents/05): every share rounded down, the missing points one each
// to the largest remainders. Equal remainders: the lower share first, then the earlier row (agents/05_work/paste.js, callShares).
// The same arithmetic as there, digit by digit: 40/7 and -100/7 have equal remainders on paper, and the computer's last digit decides.
export function points(values, whole) {
  const n = values.filter(num).length;
  if (!n || !num(whole)) return values.map(() => null);
  const share = values.map(v => num(v) ? 100 * v / n : null), out = share.map(x => x === null ? null : Math.floor(x + 1e-9) + 0);
  const order = share.map((x, i) => x === null ? null : [x - out[i] > 1e-9 ? x - out[i] : 0, i, out[i]]).filter(Boolean).sort((a, b) => b[0] - a[0] || a[2] - b[2] || a[1] - b[1]);
  let missing = whole - out.reduce((a, b) => a + (b ?? 0), 0);
  for (let k = 0; missing > 0; k = (k + 1) % order.length, missing--) out[order[k][1]]++;
  return out;
}

const WORDS = {held: {take: 'HOLD', cheaper: 'SPLIT', away: 'AGAINST'}, flat: {take: 'TAKE', cheaper: 'NO CLEAR LEAD', away: 'STAY AWAY'}};
const TONE = {take: 'for', cheaper: 'split', away: 'against', none: 'none'};

// The steady word (doc194/05): it changes at once when the total is 5 points or more past the line of the word on the
// screen, or after 10 s past it. A new key, a pause or 5 s of silence starts it fresh. `mem` is {key, now, since, to, at}.
export function steadyWord(mem, key, at, t, answered) {
  const raw = bucket(t, answered);
  if (raw === 'none') return mem && mem.key === key && at - mem.at <= RULES.word.kept ? {...mem, waiting: false} : null;
  if (!mem || mem.paused || mem.key !== key || at < mem.at || at - mem.at > RULES.silence) return {key, now: raw, since: null, to: null, at, waiting: false};
  if (raw === mem.now) return {key, now: raw, since: null, to: null, at, waiting: false};
  const past = mem.now === 'take' ? RULES.score.take - t : mem.now === 'away' ? t - RULES.score.away :
    raw === 'take' ? t - RULES.score.take : RULES.score.away - t;
  const since = mem.to === raw ? mem.since : at;
  if (past >= RULES.word.past - 1e-9 || at - since >= RULES.word.wait) return {key, now: raw, since: null, to: null, at, waiting: false};
  return {key, now: mem.now, since, to: raw, at, waiting: true};
}

// ---------------------------------------------------------------- waiting for a signal

// How far Nifty is from the next purchase of each live book (paper.evaluate_pullback, evaluate_orb; wording agents/18).
// The numbers it needs are not in the publication of 24 Dec, so they are handed in: the high and low of the last 45 minutes
// with their times and the deepest price since the later of the two (`back`), `resting` in range mode, `traded` when this move
// was bought already, and the opening range with the sides used up. On an expiry day the Pullback book trades another rule
// (paper.evaluate_spot_breakout: Nifty breaks its last 12 minutes, runs 5 points on, comes back within 2): no single distance.
export function nearSignal(spot, nowS, {pullback, openingRange} = {}, day, expiryDay = false) {
  const out = [], end = clock(day, RULES.buysUntil), over = num(end) && nowS >= end;
  const row = (src, side, kind, points, extra) => out.push({src, side, kind, points: num(points) ? tidy(points) : null, used: null, ...extra});
  const done = {why: `no purchase after ${RULES.buysUntil}`};
  if (over) row('apex_edge', null, 'done', null, done);
  else if (expiryDay) row('apex_edge', null, null, null, {why: 'expiry day: this book buys a break of the last 12 minutes after a return to it, two steps and no single distance'});
  else if (pullback?.resting) row('apex_edge', null, 'resting', null, {why: 'waits for a new high or low of the day'});
  else if (!pullback || !num(spot)) row('apex_edge', null, null, null, {why: 'the 45-minute high, low and direction are not published'});
  else {
    const {hi, lo, tHi, tLo, back} = pullback, p = RULES.pullback, move = hi - lo, up = tHi > tLo, side = up ? 'CE' : 'PE', far = up ? hi : lo;
    const edge = share => far - (up ? 1 : -1) * share * move, gone = (far - spot) * (up ? 1 : -1) / move, most = (far - back) * (up ? 1 : -1) / move;
    const zone = [edge(p.zone[0]), edge(p.zone[1])].sort((a, b) => a - b);
    if (move < p.range) row('apex_edge', null, 'move', p.range - move, {moved: tidy(move), needs: p.range});
    else if (nowS - Math.max(tHi, tLo) < p.settle) row('apex_edge', side, 'settling', null, {why: 'the move is still running', zone});
    else if (pullback.traded) row('apex_edge', side, 'traded', null, {why: 'this move was bought already; waits for a new one', zone});
    else if (most > p.zone[1] + p.slack) row('apex_edge', side, 'spent', null, {why: 'it fell back too far; waits for a new move', zone});
    else row('apex_edge', side, gone >= p.zone[0] && gone <= p.zone[1] ? 'in the zone' : gone < p.zone[0] ? 'zone' : 'past the zone',
      gone >= p.zone[0] && gone <= p.zone[1] ? 0 : Math.min(Math.abs(spot - zone[0]), Math.abs(spot - zone[1])), {zone});
  }
  if (over) row('spot_orb45', null, 'done', null, done);
  else if (!openingRange || !num(spot)) row('spot_orb45', null, null, null, {why: 'the opening range and the sides already used are not published'});
  else {
    const used = openingRange.used || [], from = clock(day, RULES.openingRange.start) + RULES.openingRange.seconds, usedText = used.map(word).join(', ') || null;
    if (nowS <= from) row('spot_orb45', null, 'forming', null, {why: 'the first 45 minutes are still running'});
    else if (used.length > 1) row('spot_orb45', null, 'done', null, {why: 'both sides used today', used: usedText});
    else for (const side of ['CE', 'PE']) if (!used.includes(side)) {
      const level = side === 'CE' ? openingRange.hi : openingRange.lo;
      row('spot_orb45', side, 'break', Math.max(0, side === 'CE' ? level - spot : spot - level), {level, used: usedText});
    }
  }
  return out;
}

// ---------------------------------------------------------------- the sale of a finished trade

const REASONS = {TARGET: 'target', LOCK: 'profit lock', STOP: 'stop', TIME: 'time limit', BOOK: 'level reached', TRAIL: 'trailing stop', FWD_TRAIL: 'trailing stop', FLOOR: 'profit floor'};
export function receipt(t, names) {
  const why = String(t.reason || ''), legs = [t.fill_in, t.fill_out];
  const reason = REASONS[/^[A-Z_]+/.exec(why)?.[0]] ?? 'exit rule';
  const basis = t.unpriced || legs.includes('ltp') ? 'unpriced' : legs.every(x => x === 'sweep') ? 'full-size prices' :
    legs.every(x => x === 'sweep' || x === 'touch') ? 'best-price estimate' : 'basis unknown';
  const minutes = num(t.hold_s) ? Math.round(t.hold_s / 60) : num(t.t_out) ? Math.round((t.t_out - t.t_in) / 60) : null;
  const book = names?.[t.src]?.short ?? t.src ?? 'book not recorded', money = rupees(t.net_rs);
  const parts = [hms(t.t_out)?.slice(0, 5), book, `${t.strike ?? '–'} ${word(t.rr) ?? '–'}`, `${minutes ?? '–'} min`, money, reason && reason[0].toUpperCase() + reason.slice(1)];
  return {rs: t.net_rs ?? null, book, contract: parts[2], reason, minutes, basis, time: parts[0] ?? null, line: parts.every(Boolean) ? parts.join(' · ') : null,
    text: `SOLD ${money ?? '—'} · ${book} ${parts[2]} · ${reason} · ${minutes ?? '–'} min · ${basis}`, why: why || null};
}

// ---------------------------------------------------------------- one publication

// May this publication be read, and which of the six words describes it (doc194/02, BUILD, original pause list)?
function publication(s, nowS) {
  const at = s.published_s, age = nowS - at, live = s.mode === 'live', lag = s.health?.lag_s, p = s.pos;
  const why = !num(at) ? 'no publication yet' : s.phase === 'CLOSED' ? 'the market is closed' :
    s.blackout?.on ? `data guard: ${s.blackout.why || 'on'}` : live && !(num(lag) && Math.abs(lag) <= RULES.lag) ? 'the laptop clock and the feed disagree' :
      live && s.feed !== 'LIVE' ? 'the feed is not live' : s.conductor?.inputs?.paused ? 'the account paused its inputs' :
        p && (p.unresolved || p.adjustment || p.stale) ? 'the position is not settled' : age > RULES.silence ? 'no new data' : null;
  return {at, age, usable: why === null, why,
    state: !num(at) ? 'WAITING' : s.phase === 'CLOSED' ? 'NOT NOW' : age > RULES.old ? 'OLD' : why ? 'PAUSED' : 'LIVE'};
}

export function expected(state, files = {}, nowMs = null, memory = null) {
  const s = state || {}, names = files.names || NAMES || {}, mem = memory || {};
  const nowS = nowMs == null ? s.published_s : nowMs / 1000, pub = publication(s, nowS), pubS = pub.at;
  const day = String(s.now || '').slice(0, 10), pos = s.pos || null, slice = s.slice_limit || RULES.slice;
  const trades = (Array.isArray(s.trades) ? s.trades : []).filter(t => t && !t.adjustment), last = trades[0] || null;
  const fields = {}, unsettled = [], checks = [], next = {}, v0 = name => fields[name].value;
  // One open point. `given`: what this file returns all the same, because one source (named in `why`) does give a rule; else null.
  const settle = (field, why, choices, given = null) => { if (!unsettled.some(u => u.field === field)) unsettled.push({field, why, choices, given}); };
  // One value. `at`: when it was true. `limit`: seconds after which it is called OLD. `final`: a booked figure does not age.
  // `runs`: true when this value goes on during a data pause.
  // `none`: it cannot exist in this situation, so a missing value reads NOT NOW instead of WAITING. State null: the sources
  // do not settle this value, so there is nothing to compare the page with.
  const put = (name, value, o = {}) => {
    const age = o.final ? null : num(o.at) ? nowS - o.at : num(pub.age) ? pub.age : null, missing = value === null || value === undefined;
    fields[name] = {value: missing ? null : value, unit: o.unit ?? null, ageMs: age === null ? null : Math.round(age * 1000),
      state: missing && (o.choices || o.open) ? null : o.final && !missing ? 'FINAL' : missing && o.none ? 'NOT NOW' : o.state ?? (pub.state !== 'LIVE' && !(o.runs && pub.state === 'PAUSED') ? pub.state : missing ? 'WAITING' : num(o.limit) && age > o.limit ? 'OLD' : 'LIVE'),
      from: o.from ?? null, why: missing ? o.why ?? 'missing in the publication' : o.why ?? null, ...(o.choices ? {choices: o.choices} : {})};
    if (o.choices && missing) settle(name, o.why, o.choices);
    return fields[name].value;
  };

  // ---- which of the five situations
  let status = pos ? 'held' : s.pos_pending ? 'pending' : s.phase === 'CLOSED' ? 'closed' :
    last && num(last.t_out) && nowS >= last.t_out ? 'sold' : 'flat';
  if (!num(pubS)) status = null;
  put('status', status, {from: 'pos, pos_pending, phase, trades[0].t_out', why: 'no publication yet'});
  if (status === 'flat' && ['PRE', 'POST'].includes(s.phase)) settle('status', `phase ${s.phase} is neither flat nor closed in BUILD.md`, ['flat', 'closed'], 'flat');
  if (status === 'sold' && nowS - last.t_out > RULES.sold) settle('status after a sale',
    'BUILD and docs/188 keep the trade on the card until the next signal, but BUILD also wants the two live books and the best candidate on the flat card; which of the two shows after the first minute (60 s today) is not written', ['sold', 'flat'], 'sold');

  // ---- which contract is on the card
  const pend = status === 'pending' ? splitKey(s.pos_pending.key) : null, done = status === 'sold' || status === 'closed' ? last : null;
  const who = pos ? {strike: pos.strike, side: pos.rr, expiry: pos.expiry} : pend ? pend : done ? {strike: done.strike, side: done.rr, expiry: splitKey(done.key)?.expiry ?? s.w0} :
    status === 'flat' && files.selected ? {strike: files.selected.strike, side: files.selected.side, expiry: s.w0} : null;
  const final = !!done, src = pos ? pos.src : pend ? (s.pos_pending.book !== 'conductor' ? s.pos_pending.book : null) ?? s.conductor?.owner : done?.src;
  const named = src ? names[src] : null, held = status === 'held';
  // Why a value of an open trade cannot exist in this situation. Such a value reads NOT NOW, not WAITING.
  const why0 = {flat: 'no trade is open', pending: 'the purchase is on its way', sold: 'the trade is over', closed: done ? 'the trade is over' : 'no trade today'}[status] ?? 'missing in the publication';
  const none = !held;
  const t0 = pos || done;
  put('book', src ? named?.name ?? src : pend ? 'the account' : null, {final, from: 'src, book_names.json name', none: !src, why: src && !named ? 'a code without a name is shown as itself' : src ? null : t0 ? 'book not recorded' : why0});
  put('bookShort', src ? named?.short ?? src : pend ? 'the account' : null, {final, none: !src, from: 'src, book_names.json short', why: src ? null : t0 ? 'book not recorded' : why0});
  const chosen = {why: 'which option is the best candidate while flat is not defined in any source', choices: [`${s.atm} CE`, `${s.atm} PE`]};
  const open = status === 'flat' && !who, c0 = open ? chosen : {none: !who, why: 'no trade today'};
  put('strike', who?.strike, {final, unit: 'Nifty points', from: 'pos.strike | pos_pending.key | trades[0].strike', ...c0});
  put('side', word(who?.side), {final, open, none: !who, from: 'pos.rr | pos_pending.key | trades[0].rr', why: c0.why});
  put('expiry', who?.expiry, {final, open, none: !who, unit: 'date', from: 'pos.expiry | key', why: c0.why});

  // ---- size and price
  const t = t0, units = t?.qty ?? null, sizeWhy = pend ? 'the quantity and the price are fixed at the purchase' : why0;
  put('units', units, {final, none: !t && !pend, unit: 'units', from: 'qty', why: sizeWhy});
  put('lots', t?.lots ?? null, {final, none: !t && !pend, unit: 'lots', from: 'lots', why: sizeWhy});
  if (t && t.lots * (s.lot_size || RULES.lot) !== t.qty) checks.push(`lots ${t.lots} x ${s.lot_size || RULES.lot} is not ${t.qty} units`);
  const ownPrice = t && t.true_fill !== false && num(t.fill_entry), paid = ownPrice ? t.fill_entry : null, fee = num(t?.buy_fee) ? t.buy_fee : null;
  put('paid', paid, {final: true, none: !t && !pend, unit: 'Rs per unit', from: 'fill_entry (the account\'s own price, not `entry`)', why: t ? 'the account\'s own price is not recorded' : sizeWhy});
  put('moneyIn', num(paid) && num(fee) && num(units) ? paid * units + fee : null, {final: true, none: !t && !pend, unit: 'Rs', from: 'fill_entry x qty + buy_fee', why: sizeWhy});
  const market = c => {                                                 // an option's top quote and its five levels, each with its time
    const q = c && c.expiry === s.w0 ? (s.heroes || []).find(h => h?.strike === c.strike && h.rr === c.side) || null : null;
    const d = files.nifty_breadth?.anchors?.context?.depth?.[`${c?.strike}|${c?.side}`], age = num(d?.stamp) ? pubS - d.stamp : null;
    const at = q && num(q.age_s) ? pubS - q.age_s : null, two = list => list?.map(x => [x[0], x[1]]);
    return {q, at, fresh: at !== null && q.age_s >= 0 && q.age_s <= RULES.quoteAge && num(q.bid) && num(q.ask) && 0 < q.bid && q.bid <= q.ask, deep: age !== null && age >= -1 && age <= RULES.quoteAge ? {at: d.stamp, bids: two(d.bids), asks: two(d.asks)} : null};
  };
  const mk = market(who), quoteAt = mk.at, spot = num(pos?.spot_now) && pos.on_spot ? pos.spot_now : s.spot;
  // A data pause in which the engine lets stops act (blackout.exits_ok) and calls the held price fresh: the money runs on, only the
  // score waits for the end of the pause (engine_main.publish 25 Dec 19:57, app.js 20:16; before that the price stood still).
  const runs = !!pos && !pos.mark_stale && s.blackout?.on === true && s.blackout.exits_ok === true && publication({...s, blackout: {...s.blackout, on: false}}, nowS).state === 'LIVE';
  put('now', pos ? pos.last : done ? done.fill_exit : null, {final, runs, none: !t && !pend, unit: 'Rs per unit', at: quoteAt ?? pubS, limit: RULES.quoteAge, state: pos?.mark_stale && pub.state === 'LIVE' ? 'OLD' : undefined,
    from: pos ? 'pos.last (last trade of the option, the price the rules read)' : 'trades[0].fill_exit (the account\'s sale price)', why: pend ? sizeWhy : why0});

  // ---- the account's result after charges
  let net = null;
  if (pos && num(paid) && num(fee) && num(units) && num(pos.last)) {
    // agents/13: (151.55 - 135.70) x 715 - 67.30 = +11,265. The sale charge is not in it: docs/188 "If sold now also takes off the charge of selling"
    net = (pos.last - paid) * units - fee;
  } else if (done) {
    net = num(done.net_rs) ? done.net_rs : null;                       // also when a leg was "unpriced": the account books that money (paper.close_trade)
    if (num(net) && num(done.fill_exit) && num(paid) && num(units)) {
      const again = (done.fill_exit - paid) * units - charge(units, paid * units, true, slice) - charge(units, done.fill_exit * units, false, slice);
      if (Math.abs(again - net) > .02) checks.push(`the booked result ${net} is not what its own prices and charges give (${again.toFixed(2)})`);
    }
  }
  const moneyAge = {final, runs, at: quoteAt ?? pubS, limit: RULES.quoteAge, state: fields.now.state === 'OLD' ? 'OLD' : undefined, none: !t && !pend, why: done ? 'the account booked no result of its own for this sale' : sizeWhy};
  put('netRs', net, {...moneyAge, unit: 'Rs', from: pos ? '(pos.last - fill_entry) x qty - buy_fee' : 'trades[0].net_rs'});
  put('netPct', num(net) && paid > 0 && units > 0 ? 100 * net / (paid * units) : null, {...moneyAge, unit: '% of the money paid', from: 'netRs / (fill_entry x qty), as truefill.after_costs'});
  put('bestRs', pos && num(paid) && num(fee) && num(units) && num(pos.best_prem) ? (pos.best_prem - paid) * units - fee : null, {none, runs, unit: 'Rs', from: '(pos.best_prem - fill_entry) x qty - buy_fee', why: why0});

  // ---- stop, target, floor, near
  const ex = pos ? exits(pos, spot) : null, exitWhy = pos ? 'this exit plan publishes no such level' : why0, live = {at: quoteAt ?? pubS, limit: RULES.quoteAge, runs};
  put('stop', ex?.stop?.price, {...live, none, unit: 'Rs per unit', from: ex?.stop?.from, why: exitWhy});
  put('stopKind', ex?.stop?.kind, {...live, none, from: 'option | floor | nifty: whichever is the fewest option rupees away', why: exitWhy});
  put('stopLevel', ex?.stop?.level ?? null, {...live, none: true, unit: 'Nifty points', from: 'pos.stop_spot when the nearest stop is a Nifty level', why: held ? 'the nearest stop is an option price' : why0});
  put('stopAway', ex?.stop?.rupees, {...live, none, unit: 'Rs per unit', from: 'now - stop', why: exitWhy});
  put('stopAwayPoints', ex?.stop?.points, {...live, none, unit: 'Nifty points', from: 'stopAway / |delta|', why: exitWhy});
  put('target', ex?.target?.price, {...live, none, unit: 'Rs per unit', from: ex?.target?.from, why: exitWhy});
  put('targetLevel', ex?.target?.level ?? null, {...live, none: true, unit: 'Nifty points', from: 'pos.target_spot', why: held ? 'the target is an option price' : why0});
  put('targetAway', ex?.target?.rupees, {...live, none, unit: 'Rs per unit', from: 'target - now', why: exitWhy});
  put('floor', pos?.lock_armed && num(pos.lock_floor) ? pos.lock_floor : null, {unit: 'Rs per unit', none: true, runs, from: 'pos.lock_floor once pos.lock_armed', why: pos ? 'no profit is locked yet' : why0});
  put('near', ex?.near, {...live, none: true, from: `within ${100 * RULES.near} % of pos.entry (voice.py)`, why: pos ? 'no exit is near' : why0});
  // the same mark after voice.py's wait: a change must last 10 s before it shows (without it the mark blinks, see test part sweep)
  let mark = null;
  if (pos) { const m = mem.near && mem.near.t_in === pos.t_in && mem.near.key === pos.key ? mem.near : null, raw = ex.near, since = m && m.to === raw ? m.since : nowS;
    mark = !m ? {key: pos.key, t_in: pos.t_in, shown: raw, to: raw, since: nowS} : {...m, to: raw, since, shown: raw === m.shown || nowS - since >= RULES.nearWait ? raw : m.shown}; next.near = mark; }
  put('nearSteady', mark?.shown, {...live, none: true, from: 'near, once the change has lasted 10 s (voice.py _hold)', why: pos ? 'no exit is near, or not yet for 10 s' : why0});
  put('selling', pos ? !!pos.pending : null, {none, from: 'pos.pending (an exit is decided and waits for a price)', why: why0});
  if (pos) {
    settle('near', 'BUILD asks for NEAR STOP but gives no distance; voice.py calls an exit near within 4 % of the rule\'s entry price (its own pill also waits 10 s); the old page used a quarter of the way from entry to the Nifty stop',
      ['4 % of entry, no wait (used here)', '4 % of entry after 10 s', 'a quarter of the way left, Nifty stop only'], ex.near ?? 'none near');
    if (ex.target?.level) settle('target', 'an Opening range target is a Nifty level; its place on an option-price bar needs the option\'s delta', [ex.target.level, ex.target.price], ex.target.price);
    if (ex.deltaAssumed) checks.push('no delta published: 0.5 was used to turn Nifty points into option rupees');
  }

  // ---- time
  const maxHold = pos && num(pos.max_hold_s) && pos.max_hold_s > 0;
  const limits = pos && (num(pos.t_in) || !maxHold) ? [
    maxHold ? pos.t_in + pos.max_hold_s : null, clock(day, pos.time_exit), clock(day, pos.expiry === day ? '15:25' : s.flatten_at)].filter(num) : [];
  const timeState = pub.state === 'OLD' ? 'OLD' : 'LIVE';                // a clock keeps running while prices pause
  put('heldS', pos ? num(pos.t_in) ? Math.max(0, nowS - pos.t_in) : null : done ? done.hold_s ?? (num(done.t_out) && num(done.t_in) ? done.t_out - done.t_in : null) : null, {final, none, state: timeState, unit: 's', from: 'now - pos.t_in | trades[0].hold_s', why: why0});
  put('leavesInS', limits.length ? Math.max(0, Math.min(...limits) - nowS) : null, {none, state: timeState, unit: 's', from: 'the earliest of t_in + max_hold_s, time_exit, flatten_at', why: exitWhy});
  const asked = pend ? clock(day, s.pos_pending.time) : null;
  put('buyingS', num(asked) ? Math.max(0, nowS - asked) : null, {none: !pend, unit: 's', from: 'now - pos_pending.time', why: pend ? 'the signal has no time' : 'no purchase is on its way'});

  // ---- if everything is sold now, and what a round trip costs
  const fill = pos ? `${pos.key}|${pos.t_in}` : null, sources = {};
  if (pos && num(paid) && num(fee)) {
    if (mk.fresh && mk.deep && mk.deep.at >= pos.t_in && mk.at >= pos.t_in) {
      const got = walk(mk.deep.bids, units, false, mk.q.bid, mk.q.bqty);
      if (got) sources.depth = {units: got.units, of: units, net: got.units === units ? netAt(got.average, units, paid, fee, slice) : null, at: Math.min(mk.at, mk.deep.at), average: got.average};
    }
    const q = files.observer?.analysis?.queue, exit = q?.exit, r = q?.result, leg = exit?.verdict === 'top' ? exit.top : exit?.sweep;
    if (q && leg && q.k === `${pos.strike}|${pos.rr}` && q.qty === units && exit.quoteAt >= pos.t_in && exit.depthAt >= pos.t_in &&
        r?.basisKind === 'account' && !r.unpriced && Math.abs(r.debit - (paid * units + fee)) < .02) {
      const mine = leg.units === units ? netAt(leg.avg, units, paid, fee, slice) : null;
      sources.observer = {units: leg.units, of: units, net: mine, at: Math.min(exit.quoteAt, exit.depthAt), average: leg.avg};
      if (num(mine) && num(r.netRs) && Math.abs(mine - r.netRs) > .02) checks.push(`the observer's sale result ${r.netRs} is not what its own prices give (${mine.toFixed(2)})`);
    }
  }
  const seen = Object.values(sources).filter(x => nowS - x.at <= RULES.sale.keep).sort((a, b) => b.at - a.at)[0];
  const kept = fill && mem.sale?.fill === fill && mem.sale.of === units && nowS - mem.sale.at <= RULES.sale.keep && nowS >= mem.sale.at ? mem.sale : null;
  const sale = seen && (!kept || seen.at >= kept.at) ? {fill, ...seen} : kept;
  if (sale) next.sale = sale;
  const saleAt = {none, at: sale?.at, state: sale ? 'LIVE' : pos ? pub.state === 'LIVE' ? 'WAITING' : pub.state : undefined};
  put('endsSoon', limits.length ? Math.min(...limits) - nowS < RULES.nearClock : null, {none, state: timeState, from: 'under 5 minutes left (voice.py); BUILD names no clock warning', why: exitWhy});
  put('saleNet', sale?.net ?? null, {...saleAt, unit: 'Rs', from: 'five bids walked for the whole quantity, less both charges and the money paid',
    why: !pos ? why0 : sale ? `the bids shown take only ${sale.units} of ${sale.of}` : 'no full sale could be read in the last 10 s'});
  put('saleUnits', sale?.units ?? null, {...saleAt, unit: 'units', from: 'units the visible bids take, of qty', why: pos ? 'not read in the last 10 s' : why0});
  put('saleFresh', sale ? nowS - sale.at <= RULES.sale.fresh : null, {...saleAt, from: 'read in the last 3 s; from 3 to 10 s the line is amber (doc194/06)', why: pos ? 'not read in the last 10 s' : why0});
  put('saleApprox', pos ? pos.fill_in === 'touch' : null, {none, from: 'pos.fill_in is "touch": write ~ before the money (doc194/06)', why: why0});
  const cash = s.book?.capital_exact ?? s.book?.capital;
  const costOf = (c, m, held) => { const q = m.fresh ? held ?? allIn(cash, m.q.ask, slice, m.deep?.asks, m.q.aqty) : 0;      // held: its own quantity; flat: all the cash buys
    return q ? costInOut({units: q, bids: m.deep?.bids, asks: m.deep?.asks, bid: m.q.bid, ask: m.q.ask, bidUnits: m.q.bqty, askUnits: m.q.aqty, delta: pos?.g?.delta ?? m.q.delta, slice}) : null; };
  const cost = who && (pos || status === 'flat') ? costOf(who, mk, pos ? units ?? 0 : null) : null, noCost = !who || final || !!pend;
  const costAt = {open, none: noCost, at: quoteAt ?? pubS, limit: RULES.quoteAge, why: noCost ? status === 'flat' ? c0.why : why0 : 'no fresh price'};
  put('costRs', cost?.rs, {...costAt, unit: 'Rs', from: 'units x (average offer - average bid) + both charges'});
  put('costPoints', cost?.points, {...costAt, unit: 'Nifty points', from: 'costRs / (units x |delta|)'});
  put('costAtLeast', cost ? cost.atLeast : null, {...costAt, from: 'true when the five levels do not cover the quantity: write "at least"'});

  // ---- the total, its nine points and its word
  const scored = status === 'held' || status === 'flat', style = status === 'held' ? 'held' : 'flat', nine = status === 'held' ? 9 : 6;
  const callOf = (c, of = nine) => {
    const got = readings(s, files, c, pos, pubS), values = ROWS.map(([id, , heldOnly]) => heldOnly && !pos ? null : got[id].value);
    return {key: JSON.stringify([day, s.w0, c.strike, c.side, pos ? [pos.key, pos.t_in] : null, trades.length, last?.t_out ?? null]), at: pubS, raw: total(values), n: values.filter(num).length, of,
      rows: ROWS.map(([id, name, heldOnly], i) => ({id, name, value: values[i], ...(heldOnly && !pos ? {state: 'NOT NOW', at: null, why: 'only while a trade is open'} :
        {state: got[id].state, at: got[id].at, why: got[id].why, ...(got[id].late == null ? {} : {late: got[id].late})})}))};
  };
  const wordText = b => b === 'none' ? 'TOO FEW ANSWERS' : WORDS[style][b] ?? null;
  const call = scored && who && pub.usable ? callOf(who) : null, fresh = !!call && call.n >= RULES.score.min;
  const key = scored && who ? JSON.stringify([day, s.w0, who.strike, who.side, pos ? [pos.key, pos.t_in] : null, trades.length, last?.t_out ?? null]) : null;
  // Flat: which option the card shows is not settled, so both at-the-money options are worked out (word without steadying).
  const idle = status === 'flat' || status === 'sold', options = !idle || !pub.usable || !num(s.atm) ? [] : ['CE', 'PE'].map(side => {
    const c = {strike: s.atm, side, expiry: s.w0}, g = callOf(c, 6), p = printed(g.raw), m = market(c), k = costOf(c, m, null);
    return {...c, total: g.raw, printed: p.value, answered: g.n, possible: g.of, wordRaw: wordText(bucket(g.raw, g.n)), points: points(g.rows.map(r => r.value), p.value), ask: m.fresh ? m.q.ask : null, units: k?.units ?? null, cost: k};
  });
  const before = mem.call?.key === key && nowS >= mem.call.at ? mem.call : null, thin0 = call && !fresh;
  const shown = fresh ? call : before && (thin0 ? nowS - before.at <= RULES.word.kept : true) ? before : null;   // under 3 answers: kept 5 s; a pause: kept, with its age
  const steady = fresh ? steadyWord(mem.word, key, pubS, call.raw, call.n) : mem.word?.key === key ? {...mem.word, waiting: false, paused: mem.word.paused || !pub.usable} : null;
  if (steady) next.word = steady;
  if (shown) next.call = shown;
  if (pos && shown) next.lastHeld = {fill, src: pos.src, t_in: pos.t_in, key: pos.key, call: shown}; else if (mem.lastHeld) next.lastHeld = mem.lastHeld;
  const atSale = done && mem.lastHeld && mem.lastHeld.key === done.key && mem.lastHeld.t_in === done.t_in ? mem.lastHeld.call : null, use = shown || atSale;
  const ageS = shown ? nowS - shown.at : null, tooOld = ageS !== null && ageS > RULES.old, num1 = printed(use?.raw ?? null);
  const callState = atSale ? 'FINAL' : shown ? tooOld ? 'OLD' : pub.usable ? 'LIVE' : pub.state === 'LIVE' ? 'LIVE' : pub.state : scored ? pub.usable ? 'WAITING' : pub.state : 'NOT NOW';
  const callWhy = !scored ? done ? 'the total at the sale was not kept' : 'no score while a purchase is on its way' : !who ? c0.why : thin0 ? `only ${call.n} answers` : pub.why ?? 'no answers yet';
  const callAt = {open, none: !scored, at: use?.at, state: callState, final: !!atSale, why: callWhy};
  put('total', use ? use.raw : null, {...callAt, unit: 'points, -100 to +100', from: '100 x the average of the readings that answered'});
  put('printed', num1.value, {...callAt, unit: 'whole points', from: 'the total rounded, but never ±20 before the line is reached'});
  put('answered', (use || call)?.n ?? null, {...callAt, unit: 'readings', from: 'readings with an answer inside their age limit'});
  put('possible', scored ? nine : use?.of ?? null, {none: !scored, final: !!atSale, from: 'nine while held, six while flat', why: callWhy});
  const rawBucket = use ? bucket(use.raw, use.n) : thin0 ? 'none' : null, wordNow = steady && shown && !tooOld ? steady.now : null;
  const wordOff = tooOld ? 'no word beside a value older than 60 s' : atSale ? 'after a sale the word is SOLD' : callWhy;
  put('wordRaw', scored && !tooOld && rawBucket ? wordText(rawBucket) : null, {...callAt, from: '+20 and -20 on the true total', why: wordOff});
  put('word', wordNow ? wordText(wordNow) : thin0 && !shown ? 'TOO FEW ANSWERS' : null,
    {...callAt, from: 'doc194/05: 5 points past the line at once, else after 10 s', why: wordOff});
  put('note', steady?.waiting && shown ? `at the ${(steady.now === 'take' || steady.to === 'take') ? '+20' : '−20'} line` : null, {...callAt, none: true, state: undefined, from: 'doc194/05', why: open ? c0.why : 'the word and the number agree'});
  put('thin', use ? use.rows.filter(r => num(r.value) && Math.abs(r.value) > RULES.score.thin).length <= 3 : null, {...callAt, from: 'doc194/10: three or fewer readings take a side', why: callWhy});
  // The line since the purchase (agents/07, "The display"): the totals of this fill only, never averaged, never carried over
  let trail = pos && mem.trail?.fill === fill ? mem.trail : null;
  if (pos && fresh && (!trail || pubS > trail.recent.at(-1)[0])) { const dot = [pubS, call.raw, call.n];
    trail = {fill, first: trail?.first ?? dot, low: !trail || call.raw < trail.low[1] ? dot : trail.low, high: !trail || call.raw > trail.high[1] ? dot : trail.high, recent: [...(trail?.recent ?? []).filter(x => x[0] >= pubS - 60 - RULES.silence), dot]}; }
  if (trail) next.trail = trail;
  const minute = trail && shown ? trail.recent.filter(x => x[0] <= shown.at - 60).at(-1) : null, moved = minute ? tidy(shown.raw - minute[1]) : null, line = {...callAt, open: false, none: !held, unit: 'points', why: held ? 'no total of this trade yet' : why0};
  put('moveMinute', moved, {...line, state: moved === null ? 'NOT NOW' : callState, from: 'the total less the total 60 s earlier', why: held ? 'no total 60 s ago' : why0});
  put('moveText', moved === null ? null : Math.abs(moved) < RULES.score.still ? '● steady' : `${moved > 0 ? '▲' : '▼'} ${Math.abs(Math.round(moved))} ${moved > 0 ? 'up' : 'down'} in the last minute`, {...line, unit: null, state: moved === null ? 'NOT NOW' : callState, from: 'agents/07: under 3 points is steady', why: held ? 'no total 60 s ago' : why0});
  put('atPurchase', trail?.first[1], {...line, from: `the first total of this fill, at ${hms(trail?.first[0]) ?? '–'}${trail && trail.first[0] - pos.t_in > RULES.silence ? ' (the page came late: say since when)' : ''}`});
  put('atPurchaseAnswered', trail?.first[2], {...line, unit: 'readings', from: 'agents/07: said when it differs from the present count ("it was −40 on 5 readings")'});
  put('sincePurchase', trail && shown ? tidy(shown.raw - trail.first[1]) : null, {...line, from: 'the total less the first total of this fill'});
  const saved = pos ? (files.observer?.journal?.stages || []).find(x => { try { const id = JSON.parse(x[0]); return id[0] === pos.key && id[1] === pos.t_in; } catch { return false; } })?.[1]?.fill?.call : null;
  put('atPurchaseSaved', num(saved?.total) ? saved.total : null, {...line, state: num(saved?.total) ? 'LIVE' : 'NOT NOW', from: 'the total the recorder saved at the purchase; a page opened late may start from it instead (agents/07)', why: held ? 'the recorder has no total for this purchase' : why0});
  put('lowest', trail?.low[1], {...line, from: `lowest total of this fill, at ${hms(trail?.low[0]) ?? '–'}`});
  put('highest', trail?.high[1], {...line, from: `highest total of this fill, at ${hms(trail?.high[0]) ?? '–'}`});
  if (trail && shown) { const a = printed(trail.first[1]).value, whole = num1.value - a, exact = Math.round(shown.raw - trail.first[1]);
    if (whole !== exact) settle('sincePurchase', 'the change of the exact totals and the difference of the two printed numbers part by one; no source says which to print beside them', [signed(whole), signed(exact)], signed(exact)); }
  const share = use ? points(use.rows.map(r => r.value), num1.value) : ROWS.map(() => null);
  const rows = ROWS.map(([id, name, heldOnly], i) => { const r = (use || call)?.rows[i]; return {id, name, value: r?.value ?? null, points: share[i],
    state: atSale ? 'FINAL' : !scored || (heldOnly && !pos) ? 'NOT NOW' : open ? null : r ? pub.usable ? r.state : tooOld ? 'OLD' : pub.state : callState,
    ageMs: num(r?.at) ? Math.round((nowS - r.at) * 1000) : null, why: r ? r.why : scored && heldOnly && !pos ? 'only while a trade is open' : callWhy, ...(r?.late == null ? {} : {late: r.late})}; });
  if (shown && !pub.usable && !tooOld) settle('colour in a pause', 'the word stays for 60 s (BUILD, docs/188); doc194/02 takes the colours off a kept value at once, agents/12 keeps the colour and draws outlines', ['none', TONE[wordNow] ?? 'none'], 'none');
  if (pub.state === 'PAUSED' && pub.why === 'no new data') settle('state of 5 to 60 s old data', 'doc194/02 has PAUSED for guard, feed and clock and OLD for a late reading; BUILD says OLD after 60 s', ['PAUSED', 'OLD', 'LIVE with its age'], 'PAUSED');
  if (fresh && mem.word?.key === key && steady.now !== mem.word.now && steady.now !== 'cheaper' && mem.word.now !== 'cheaper' && Math.abs(call.raw) < 25) settle('word after a jump over both lines',
    'doc194/05 does not say whether it goes straight to the other end when the total is under 5 points past the second line', [wordText(steady.now), wordText('cheaper')], wordText(steady.now));
  if (num1.also !== null) settle('printed', 'the total is exactly a half; no source says which way to round', [num1.value, num1.also], num1.value);
  if (use && Math.abs(use.raw) < 20 && Math.abs(Math.round(use.raw)) === 20) settle('printed near a line',
    'agents/05 and BUILD print whole numbers and stop at ±19; doc194/05 and doc194/14 print one decimal there', [signed(num1.value), (use.raw > 0 ? '+' : '−') + Math.abs(use.raw).toFixed(1)], signed(num1.value));
  if (thin0) settle('fewer than three answers', 'agents/05 prints "–" and TOO FEW ANSWERS; BUILD says a value never goes blank', ['–', 'the last total with its age'], num1.value === null ? '–' : signed(num1.value));
  if (rows.some(r => r.late !== undefined)) settle('a tile past its age limit', 'it no longer counts, but no source says whether its tile shows "–" or its old points marked OLD (old points would not add up)', ['–', 'old points marked OLD'], '–');
  if (pos && !files.agree && !rows[4].value) settle('books without the wide file', 'the original falls back to the account\'s own two books; doc194/04 removes that; BUILD does not say', ['no answer', 'own two books'], 'no answer');

  // ---- today, skipped signals, distances
  const todays = trades.filter(x => num(x.net_rs)), acct = s.book?.acct, all = trades.length < RULES.tradesSent, counted = !all && num(acct?.wins) && num(acct?.losses);
  const own = all && trades.length === todays.length ? Math.round(100 * todays.reduce((a, x) => a + x.net_rs, 0)) / 100 : null;
  const today = {rs: num(acct?.day_rs) ? acct.day_rs : own, won: counted ? acct.wins : todays.filter(x => x.net_rs > 0).length, lost: counted ? acct.losses : todays.filter(x => x.net_rs < 0).length};
  if (num(acct?.day_rs) && num(own) && !acct.adj_n && !acct.legacy_n && Math.abs(acct.day_rs - own) > .02) checks.push(`the account says ${acct.day_rs} today, its trades add up to ${own}`);
  put('todayRs', today.rs, {final: true, unit: 'Rs', from: 'book.acct.day_rs = sum of trades[].net_rs', why: 'a trade today has no result of the account\'s own'});
  put('wonToday', all || counted ? today.won : null, {final: true, unit: 'trades', from: 'trades[].net_rs above zero', why: 'only the last 25 trades are published'});
  put('lostToday', all || counted ? today.lost : null, {final: true, unit: 'trades', from: 'trades[].net_rs below zero', why: 'only the last 25 trades are published'});
  put('capital', num(cash) ? cash : null, {final: true, unit: 'Rs', from: 'book.capital_exact'});
  const expiryDay = !!day && day === s.w0, sent = Array.isArray(s.voice?.waits) ? s.voice.waits.filter(Boolean) : null;
  const waits = !idle ? [] : nearSignal(s.spot, nowS, files, day, expiryDay).flatMap(w => { const told = (sent || []).filter(x => x.src === w.src);
    for (const x of told) if (num(w.points) && num(x.points) && x.side === w.side && Math.abs(w.points - x.points) > .15) checks.push(`the engine publishes ${x.points} points for ${w.src} ${w.side}, the book's own rule gives ${w.points}`);
    return w.kind !== null || !told.length ? [w] : told.map(x => ({src: x.src, side: x.side ?? null, kind: x.kind ?? x.state ?? null, points: num(x.points) ? x.points : null, used: x.used ?? null, text: x.text ?? null, from: 'voice.waits'})); });
  if (waits.some(w => w.kind === null)) settle('waits', expiryDay ? 'expiry day: the Pullback book buys by another rule with two steps; no source says how near that is' :
    'this publication has no voice.waits (added on 25 Dec); hand in files.pullback and files.openingRange', ['none']);
  const skipped = (s.conductor?.refused || []).map(r => ({at: r.time, src: r.book, side: word(r.side), strike: r.strike, why: r.why}));
  const until = s.voice?.buys_until ?? null;                              // the same on an expiry day: no contract is chosen from 14:45 on (paper.choose_contract, ZERO_DTE_NO_ENTRY)
  put('buysUntil', RULES.buysUntil, {state: 'LIVE', unit: 'clock time', from: 'pb_entry_end of both live books, on an expiry day also ZERO_DTE_NO_ENTRY (published as voice.buys_until), NOT entry_window'});
  if (until && until !== RULES.buysUntil) checks.push(`the engine says it buys until ${until}, both books stop at ${RULES.buysUntil}`);
  const slip = done ? receipt(done, names) : null;

  // ---- the header and the small cards
  put('spot', num(s.spot) ? s.spot : null, {unit: 'Nifty points', from: 'spot'});
  put('spotMove', num(s.spot) && num(s.spot_prev) ? tidy(s.spot - s.spot_prev) : null, {unit: 'Nifty points', from: 'spot - spot_prev'});
  put('vix', num(s.vix) ? s.vix : null, {from: 'vix'});
  put('waitingRs', pos && num(units) && num(pos.g?.theta_min) ? Math.abs(pos.g.theta_min) * units : null, {none, unit: 'Rs a minute', from: '|pos.g.theta_min| x qty', why: pos ? 'no decay published' : why0});
  const past = pos?.win_chance, before_ = num(past?.book_won) && num(past?.book_n) ? `${past.book_won} of ${past.book_n}` : null;
  put('wonBefore', before_, {none: true, unit: 'trades', from: 'pos.win_chance.book_won of book_n', why: pos ? 'no past count for this trade' : why0});
  if (before_) settle('wonBefore', 'agents/09 and agents/13 write "x of y won" and name no field; earlier trades of this book is the only pair of trade counts published; the old card showed a percentage of past seconds',
    [before_, `${past.p_show ?? past.p} %`], before_);
  put('lastRs', num(last?.net_rs) ? last.net_rs : null, {final: true, none: !last, unit: 'Rs', from: 'trades[0].net_rs', why: last ? 'the account booked no result of its own for this sale' : 'no trade today'});

  for (const x of Object.values(fields)) x.settled = !(x.value === null && x.state === null);
  for (const u of unsettled) if (fields[u.field]) Object.assign(fields[u.field], {settled: false, choices: u.choices});

  const v = v0;
  return {status, state: pub.state, why: pub.why, publishedS: pubS ?? null, nowS: nowS ?? null, ageMs: num(pub.age) ? Math.round(pub.age * 1000) : null,
    fields, rows, options, stops: ex?.list ?? [], sale: sources, waits, checks, unsettled, tradesToday: trades.map(t => receipt(t, names)),
    // the same facts under the names BUILD.md fixed for the page
    trade: {status, src: src ?? null, strike: v('strike'), side: who?.side ?? null, expiry: v('expiry'), lots: v('lots'), units: v('units'), paid: v('paid'), now: v('now'),
      netRs: v('netRs'), netPct: v('netPct'), bestRs: v('bestRs'), stop: v('stop'), stopKind: v('stopKind'), target: v('target'), floor: v('floor'), near: v('near'),
      heldS: v('heldS'), leavesInS: v('leavesInS'), fill: pos ? pos.t_in : done?.t_in ?? null, ageMs: pos ? fields.now.ageMs : num(pub.age) ? Math.round(pub.age * 1000) : null, state: pos ? fields.now.state : pub.state, waits, skipped,
      skippedN: s.conductor?.refused_n ?? skipped.length, buysUntil: v('buysUntil'), receipt: slip ? {text: slip.text, detail: slip} : null, today},
    insights: {key: use?.key ?? null, held: status === 'held', fill: pos?.t_in ?? null, strike: v('strike'), side: who?.side ?? null, expiry: v('expiry'), at: use?.at ?? null, ageMs: fields.total.ageMs, state: open ? null : callState,
      total: use ? Math.round(use.raw * 10) / 10 + 0 : null, shown: num1.value === null ? '–' : signed(num1.value), word: v('word'), tone: wordNow && pub.usable ? TONE[wordNow] : 'none',
      answered: v('answered'), possible: v('possible'), thin: v('thin'), note: v('note'), rows: rows.map(({id, name, points: p, value, state: st, ageMs}) => ({id, name, points: p, value, state: st, ageMs})),
      sale: sale ? {net: sale.net, units: sale.units, of: sale.of, ageMs: Math.round((nowS - sale.at) * 1000)} : null, cost: cost ? {rs: cost.rs, points: cost.points} : null},
    memory: next};
}
