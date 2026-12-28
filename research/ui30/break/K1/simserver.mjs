// K1: the rig's server (../../rig/server.mjs, its logic copied) with a clock that only moves when the page asks for the next second.
// The page's own clock (vclock.js) stands still meanwhile, so a laptop at a quarter of its speed changes nothing in what the page does.
//   node simserver.mjs --port 8861 --work DIR
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import {spawn} from 'node:child_process'; import {fileURLToPath} from 'node:url';
import {SCENARIOS} from '../../rig/scenarios.mjs'; import {patch} from '../../rig/patch.mjs'; import {Minutes} from '../../rig/minute.mjs';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(HERE, '../../../..'), RIG = path.resolve(HERE, '../../rig');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
const PORT = Number(arg('port', 8861)), STATIC = path.resolve(arg('static', path.join(ROOT, 'apex/static'))), TAPES = path.join(RIG, 'tape'), WORK = path.resolve(arg('work', path.join(HERE, 'work/sim')));
if ([8780, 8788].includes(PORT) || !(PORT > 1024)) { console.error('refused: a live port'); process.exit(2); }
const say = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
const LATE = ['indicators', 'premium_hold', 'side_watch', 'forecast_lab', 'money_map'];
const late = Object.fromEntries(LATE.map(n => { try { return [n, JSON.parse(fs.readFileSync(path.join(ROOT, 'apex/static/live', n + '.json'), 'utf8'))]; } catch { return [n, null]; } }));
const hms = (day, x) => Date.parse(day + 'T' + x.split('.')[0] + '+05:30') / 1000 + (x.includes('.') ? Number('0.' + x.split('.')[1]) : 0), ist = t => new Date((t + 19800) * 1000).toISOString();
const CLOSE = (() => { try { const d = JSON.parse(fs.readFileSync(path.join(ROOT, 'apex/static/live/nifty_breadth.json'), 'utf8')); return new Map(d.stocks.filter(x => x[4] > 0).map(x => [x[0], x[4]])); } catch { return new Map(); } })();

class Tape {                                                     // as in the rig
  constructor(name) { this.name = name; this.dir = path.join(TAPES, name); const h = JSON.parse(fs.readFileSync(path.join(this.dir, 'head.json'), 'utf8')); this.items = h.items.items; this.itemsText = JSON.stringify(h.items); this.head = h; this.m = -1; this.row = null; this.next = null; }
  open(m) { this.m = m; this.lines = zlib.gunzipSync(fs.readFileSync(path.join(this.dir, this.head.minutes[m][1] + '.gz'))).toString('utf8').split('\n'); this.i = 0; }
  step() { if (this.i >= this.lines.length) { if (this.m + 1 >= this.head.minutes.length) return null; this.open(this.m + 1); }
    const r = JSON.parse(this.lines[this.i++]), o = this.made || {s: null, f: {}}; let f = o.f; if (r.f) { f = {...f}; for (const k in r.f) f[k] = patch(f[k], r.f[k]); }
    return this.made = {t: r.t, s: r.s ? patch(o.s, r.s) : o.s, f}; }
  at(t) { if (!this.row || t < this.row.t || this.head.minutes[this.m + 1] && t >= this.head.minutes[this.m + 1][0] + 60) { let m = 0; while (m + 1 < this.head.minutes.length && this.head.minutes[m + 1][0] <= t) m++; this.open(m); this.row = this.step(); this.next = this.step(); }
    while (this.next && this.next.t <= t) { this.row = this.next; this.next = this.step(); } return this.row; }
}
// ---- moving a recorded stretch to another time of the same day: every stamp in it, whole minutes only (so minute bars stay minutes)
const FIXED = new Set(['fo_close', 'expiry_close', 'entry_window', 'flatten_at', 'time_exit', 'hi_at', 'lo_at', 'ret_basis', 'label_in', 'label_now', 'says', 'label', 'buys_until']);
const two = n => String(n).padStart(2, '0');
function shift(x, d, key) {
  if (!d || x == null) return x;
  if (typeof x === 'number') return Math.abs(x) > 1.79e9 && Math.abs(x) < 1.80e9 ? x + (x > 0 ? d : -d) : x > 1.79e18 && x < 1.80e18 ? x + d * 1e9 : x;
  if (typeof x === 'string') { if (x.length < 5 || FIXED.has(key) || x.length > 90) return x; return x.replace(/\b([01]\d|2[0-3]):([0-5]\d)(?::([0-5]\d))?\b/g, (a, h, m, s) => { const q = ((+h * 3600 + +m * 60 + +(s || 0) + d) % 86400 + 86400) % 86400; return two(Math.floor(q / 3600)) + ':' + two(Math.floor(q / 60) % 60) + (s != null ? ':' + two(q % 60) : ''); }); }
  if (Array.isArray(x)) return x.map(v => shift(v, d, key));
  if (typeof x === 'object') { const o = {}; for (const k in x) o[k] = k === 'at' && x.label === 'forced flat' ? x[k] : shift(x[k], d, k); return o; }
  return x;
}
// ---- one trade after another: parts of tapes set end to end. part: {tape, from, to, at, buy (made-up purchase time for a stretch that begins with the trade on), sig}
const CHAINS = {
  // Opening range 25450 PUT sold 10:26:48 -> 5 s later the Pullback signal 25400 PUT, bought, sold with a loss -> 3 s later the SAME option bought again -> then a CALL
  chain1: {parts: [{tape: 'orb', from: '10:24:20', to: '10:26:50', at: '10:24:20'}, {tape: 'loss', from: '11:06:50', to: '11:10:52', at: '10:26:50'}, {tape: 'loss', from: '11:06:52', to: '11:10:53', at: '10:30:52'}, {tape: 'ce', from: '11:52:53', to: '11:55:30', at: '10:34:53', buy: '10:34:58.4', sig: '10:34:57'}], history: 300, say: 'put, put, the same put again, call'},
  // a CALL sold -> 14 s later the Opening range PUT
  chain2: {parts: [{tape: 'ce', from: '12:13:30', to: '12:16:02', at: '12:13:30'}, {tape: 'orb', from: '10:00:02', to: '10:03:30', at: '12:16:02'}], history: 300, say: 'call, then a put of the other book 14 s later'},
  // Pullback PUT sold at its target -> 19 s later the Opening range PUT of another strike
  chain3: {parts: [{tape: 'apex', from: '09:43:30', to: '09:45:58', at: '09:43:30'}, {tape: 'orb', from: '09:59:58', to: '10:03:30', at: '09:45:58'}], history: 300, say: 'winning put, then the other book'},
  // a sale, and the next signal in the very next publication
  chain5: {parts: [{tape: 'orb', from: '10:25:30', to: '10:26:49', at: '10:25:30'}, {tape: 'loss', from: '11:06:54', to: '11:08:20', at: '10:26:49', loose: 1}], history: 200, say: 'sale, signal 0.5 s later, purchase 1 s after that'},
  // sold and bought again between two publications: the page never sees a flat account
  chain6: {parts: [{tape: 'orb', from: '10:25:30', to: '10:26:48.4', at: '10:25:30'}, {tape: 'loss', from: '11:06:55', to: '11:08:20', at: '10:26:48.5', loose: 1, sold: '10:26:49'}], history: 200, say: 'trade A, then at once trade B of another book and option'},
  chain7: {parts: [{tape: 'loss', from: '11:09:30', to: '11:10:50.9', at: '11:09:30'}, {tape: 'loss', from: '11:06:55', to: '11:08:20', at: '11:10:51', loose: 1, sold: '11:10:52'}], history: 200, say: 'the same option again, no flat publication between'},
  // a signal that is never bought
  chain8: {parts: [{tape: 'loss', from: '11:06:20', to: '11:06:54.4', at: '11:06:20'}, {tape: 'loss', from: '11:05:30', to: '11:06:30', at: '11:06:54.5', loose: 1}], history: 180, pending: 10, say: 'a signal 10 s long, then nothing bought'},
  // a sale, 4 s later a signal that lapses after 10 s
  chain9: {parts: [{tape: 'orb', from: '10:25:30', to: '10:26:50', at: '10:25:30'}, {tape: 'loss', from: '11:06:41', to: '11:06:54.4', at: '10:26:50', loose: 1}, {tape: 'loss', from: '11:05:30', to: '11:06:30', at: '10:27:03.5', loose: 1}], history: 200, pending: 10, say: 'sold, then a signal that is not bought'},
  // the same option bought twice by the Opening range book: sale and new purchase 25 s apart
  chain4: {parts: [{tape: 'orb', from: '10:25:00', to: '10:26:50', at: '10:25:00'}, {tape: 'orb', from: '09:59:50', to: '10:02:30', at: '10:26:50'}], history: 300, say: 'the same option, the same book, 25 s after the sale'},
};
class Chain {
  constructor(c) {
    this.day = '2026-12-24'; this.parts = c.parts.map(p => ({...p, T: new Tape(p.tape), a: hms(this.day, p.from), b: hms(this.day, p.to), s: hms(this.day, p.at)}));
    for (const p of this.parts) { p.d = p.s - p.a; if (p.d % 60 && !p.loose) throw Error('a part must be moved by whole minutes: ' + p.d); if (p.sold) p.soldList = new Tape(this.parts[this.parts.indexOf(p) - 1]?.tape).at(hms(this.day, p.sold)).s.trades.map(x => shift(x, this.parts[this.parts.indexOf(p) - 1].d)); if (p.buy) { p.tin = hms(this.day, p.buy); p.tsig = hms(this.day, p.sig); } }
    this.pi = 0; this.head = {...this.parts[0].T.head, trades: this.parts.flatMap(p => p.T.head.trades.map(t => ({...t, t_in: t.t_in + p.d})))}; this.items = this.parts[0].T.items; this.itemsText = this.parts[0].T.itemsText;
    this.base = null; this.first = this.parts[0].T.head.first; this.lastT = this.parts.at(-1).s + this.parts.at(-1).b - this.parts.at(-1).a;
  }
  get cur() { return this.parts[this.pi]; }
  wrap(r, p) { return r && {t: r.t + p.d, o: r, p}; }
  at(t) {
    while (this.pi + 1 < this.parts.length && t >= this.parts[this.pi + 1].s) { this.pi++; this.fresh = true; }
    const p = this.cur; this.row = this.wrap(p.T.at(t - p.d), p);
    const n = p.T.next && p.T.next.t < p.b ? p.T.next : null, q = this.parts[this.pi + 1];
    this.next = n ? this.wrap(n, p) : q ? {t: q.s, o: null, p: q} : null; return this.row;
  }
}
// ---- a running session: one page
const sessions = new Map();
class Session {
  constructor(id, q) {
    const base = SCENARIOS[q.scenario], ch = CHAINS[q.scenario], c = this.sc = ch ? {...ch, chain: true, at: ch.parts[0].at} : {...(base || SCENARIOS.held_win)}; c.name = q.scenario;
    for (const k of ['src', 'fault', 'at', 'to']) if (q[k]) c[k] = q[k]; for (const k of ['skew', 'secs', 'after', 'every', 'pending']) if (q[k] != null && q[k] !== '') c[k] = Number(q[k]);
    if (c.fault) { c.secs ??= 12; c.after ??= 15; } if (q.stocks) c.stocks = Number(q.stocks); if (q.observer === '0') c.observer = false; if (q.files === '0') c.files = false;
    this.id = id; this.tape = ch ? new Chain(ch) : new Tape(c.tape); const T = this.tape, day = this.day = T.head.day;
    this.t0 = hms(day, c.at); this.t1 = ch ? T.lastT - .6 : Math.min(hms(day, c.to), T.head.last); if (c.closed) c.shift = hms(day, '15:46:00') - this.t0;
    this.history = Math.min(Number(q.warm ?? ch?.history ?? 360), this.t0 - (ch ? T.first : T.head.first)); this.start = this.t0 - this.history; this.VT = this.start;
    this.minutes = new Minutes(ROOT, day, late); this.hist = []; this.evid = []; this.wrote = {}; this.lastSent = this.start; this.hb = 0; this.n = 0; this.bytes = 0;
    this.dir = path.join(WORK, String(id)); fs.rmSync(this.dir, {recursive: true, force: true}); this.LIVE = path.join(this.dir, 'live'); this.EVID = path.join(this.dir, 'evidence'); fs.mkdirSync(this.LIVE, {recursive: true}); fs.mkdirSync(this.EVID, {recursive: true});
    if (c.observer !== false) this.obs = new Observer(this);
    T.at(this.start - .001); this.lab = -1e9;
  }
  laptop(t = this.VT) { return t + (this.sc.skew || 0) + (this.sc.shift || 0); }
  inFault(kind, t = this.VT) { const c = this.sc; if (c.fault !== kind) return null; let x = t - this.t0 - c.after; if (x < 0) return null; if (c.every > 0) x %= c.every; return x; }
  ages(t = this.VT) { const e = this.inFault('engine', t), g = this.inFault('gap', t), c = this.sc; return {gateway_time_s: this.laptop(t), engine_age_ms: Math.round(((e != null && e < c.secs) ? e * 1000 : 0) + 60), feed_age_ms: Math.round(((g != null && g < c.secs) ? g * 1000 : 0) + 90)}; }
  dress(row, t) {                                                 // the rig's dress(): what the minute row and the scenario add
    const c = this.sc; let s = c.closed ? row.s : this.minutes.publication(row.s, row.t);
    if (c.src && s.pos) { const p = {...s.pos, src: c.src, source_instance: c.src, exit_plan: 'source'}; if (!p.rules && c.src !== 'apex_edge' && c.src !== 'spot_orb45') p.rules = {book: 'council', sl_pct: 15, sl_px: +(p.entry * .85).toFixed(2), hold_s: 1800, clock_left_s: Math.max(0, 1800 - (p.hold_s || 0)), peak_pct: p.gain_peak_pct ?? null};
      const al = s.conductor?.alignment; s = {...s, pos: p, conductor: {...s.conductor, src: s.conductor?.src != null ? c.src : s.conductor?.src, alignment: al ? {...al, src: c.src, source_instance: c.src} : al}}; }
    if (c.pending && !s.pos) { const tr = this.tape.head.trades.find(x => x.t_in > row.t && x.t_in - row.t <= c.pending); if (tr) s = {...s, pos_pending: {key: tr.key, time: ist(tr.t_in - c.pending).slice(11, 19), why: tr.why, book: tr.src}}; }
    if (c.closed) s = {...s, phase: 'CLOSED', now: s.now.slice(0, 11) + ist(t + c.shift).slice(11, 19), published_s: row.t + c.shift, pos: null, pos_pending: null};
    return s;
  }
  chainState(w) {                                                 // a moved publication: stamps, then the day's trades as they stand in THIS session
    const p = w.p, T = this.tape; let s = shift(this.dress(w.o, w.o.t), p.d); s.now = this.day + ' ' + ist(w.t).slice(11, 19);
    if (p.n0 == null) { p.n0 = s.trades.length; p.base = this.lastTrades || s.trades; p.base = p === T.parts[0] ? s.trades : p.soldList || p.base; }
    const own = s.trades.slice(0, s.trades.length - p.n0), list = [...own, ...p.base];
    s = {...s, trades: list}; this.lastTrades = list;
    if (p !== T.parts[0]) { const net = list.reduce((n, x) => n + (x.net_rs ?? 0), 0), ref = list.reduce((n, x) => n + (x.pnl_rs ?? 0), 0), wins = list.filter(x => x.net_rs > 0).length;
      s.book = {...s.book, trades: list.length, wins, pnl_rs: ref, capital: Math.round(100000 + net), capital_exact: +(100000 + net).toFixed(2), acct: {...s.book.acct, trades: list.length, wins, losses: list.length - wins, net_rs: +net.toFixed(2), ref_rs: ref, day_rs: +net.toFixed(2), close_rs: +(100000 + net).toFixed(2)}};
      if (s.voice?.day) s.voice = {...s.voice, day: {...s.voice.day, trades: list.length, won: wins, net_rs: +net.toFixed(2), won_net: wins, lost_net: list.length - wins}}; }
    if (p.tin) {                                                  // the stretch begins with the trade on: before the made-up purchase it is flat, then a signal
      const t = w.t;
      if (t < p.tin) { s = {...s, pos: null, pos_pending: t >= p.tsig ? {key: s.pos?.key || p.key, time: ist(p.tsig).slice(11, 19), why: 'CE', book: 'apex_edge'} : null, conductor: {...s.conductor, src: null, owner: t >= p.tsig ? 'apex_edge' : null, alignment: null}, voice: {...s.voice, hold: null, mode: 'WAITING', headline: ''}}; }
      else if (s.pos) { const fill = p.tin, hold = Math.max(0, Math.floor(t - fill)); s = JSON.parse(JSON.stringify(s)); s.pos.t_in = fill; s.pos.time_in = ist(fill).slice(11, 19); s.pos.trigger_t = p.tsig; s.pos.hold_s = hold; const q = s.pos.last; p.best = Math.max(p.best ?? q, q); s.pos.best_prem = p.best; if (s.conductor.alignment) { s.conductor.alignment.t_in = fill; s.conductor.alignment.trigger_t = p.tsig; }
        if (s.voice?.hold) { s.voice.hold.fill_t = fill; s.voice.hold.trigger_t = p.tsig; s.voice.hold.since = s.pos.time_in; s.voice.hold.held_s = hold; } if (s.pos.live_buy) { s.pos.live_buy.t = fill; s.pos.live_buy.tin = fill; } }
    }
    return s;
  }
  chainFiles(w) { const p = w.p, f = {...w.o.f}; let x = {...w.o, f};
    if (p.tin) { if (w.t < p.tin + .6) { f.agree = p.fa ??= shift(this.lastAgree, -p.d); f.trade_card = null; } else for (const k of ['agree', 'trade_card']) if (f[k]?.trade) f[k] = {...f[k], trade: {...f[k].trade, t_in: p.tin - p.d, time_in: ist(p.tin - p.d).slice(11, 19)}}; }
    return x; }
  basket(v, spot) {
    if (this.sc.stocks === 18 || !(spot > 0)) return v; this.fills ??= new WeakMap(); let x = this.fills.get(v); if (x) return x; let fresh = 0, w = 0; const at = Math.floor(v.made);
    const stocks = v.stocks.map((r, i) => { const c = CLOSE.get(r[0]); const n = r[4] == null && c && i % 9 ? [r[0], r[1], r[2], at - 1 - i % 3, +(c * (1 + (spot / this.spot0 - 1) * (.6 + (i % 5) * .2))).toFixed(2)] : r; if (n[4] != null && v.made - n[3] <= 10) { fresh++; w += n[1]; } return n; });
    this.fills.set(v, x = {...v, stocks, fresh, receiving: fresh, fresh_weight: +w.toFixed(6), status: fresh >= 50 ? 'Streaming' : 'Partial cash coverage'}); return x;
  }
  file(name, h, t) {                                              // h: one entry of this.hist
    if (this.sc.files === false || !h) return null; const row = h.row, d = h.d, tt = t - d;       // the tape's own time
    if (d) { const v = this.file0(name, row, tt); return v == null ? null : shift(v, d); } return this.file0(name, row, tt);
  }
  file0(name, row, t) {
    const k = this.sc.skew || 0, sh = (this.sc.closed ? this.sc.shift : 0) + k, day = this.day, hm = ist(t + sh).slice(11, 19); let v = row.f[name];
    if (name === 'nifty_breadth' && v) { this.spot0 ??= row.s.spot; v = this.basket(v, row.s.spot); }
    const held = row.s.pos; if (v?.trade && held && Math.abs(v.trade.t_in - held.t_in) < .001 && v.trade.t_in !== held.t_in) v = {...v, trade: {...v.trade, t_in: held.t_in}};
    if (v && (name !== 'money_map' || v.ok)) { if (!sh && !this.sc.src) return v; v = {...v}; if (Number.isFinite(v.made)) v.made += sh; if (v.trade) v.trade = {...v.trade, ...(Number.isFinite(v.trade.t_in) ? {t_in: v.trade.t_in + sh} : {}), ...(this.sc.src ? {book: this.sc.src} : {})}; return v; }
    if (!this.sc.closed) { const m = this.minutes; return name === 'side_watch' ? m.side_watch(row.t, sh) : name === 'premium_hold' ? m.premium_hold(row.t, sh) : name === 'forecast_lab' ? m.forecast_lab(t, sh) : null; }
    v = late[name]; if (!v) return null; const min = Math.floor((t + sh) / 60) * 60;
    if (name === 'indicators') return {...v, day, t: hm.slice(0, 5), made: min}; if (name === 'premium_hold') return {...v, day, t: hm.slice(0, 5)}; if (name === 'side_watch') return {...v, day, t: hm.slice(0, 5), made: min}; if (name === 'money_map') return {...v, day, t: hm.slice(0, 5)}; if (name === 'forecast_lab') return {...v, t: t + sh, now: hm, date: day}; return null;
  }
  ticks(s, all) {
    const now = [], seen = this.seen ||= new Map(), items = this.tape.items, add = (id, ...v) => { const k = JSON.stringify(v); if (all || seen.get(id) !== k) { seen.set(id, k); now.push([id, ...v, 90]); } }, mid = h => h.bid && h.ask ? Math.round((h.bid + h.ask) * 10) / 20 : null;
    for (const h of s.heroes || []) add(h.id, mid(h), h.bid, h.ask, h.bqty, h.aqty, h.ttq, null); for (const e of s.eq || []) if (e.ltp) add(e.id, e.ltp, e.ltp, e.ltp, 0, 0, 0, null);
    const id = k => items.find(x => x.key === k)?.id; if (s.fut_ltp) add(id('NIFTY|FUT'), s.fut_ltp, s.fut_bid, s.fut_ask, 0, 0, s.fut_book?.ttq ?? 0, null); if (s.spot) add(id('NIFTY|SPOT'), s.spot, s.spot, s.spot, 0, 0, 0, null);
    if (s.pos && !(s.heroes || []).some(h => h.id === s.pos.id)) add(s.pos.id, s.pos.last, s.pos.last - .1, s.pos.last + .1, 0, 0, 0, null); return now;
  }
  async advance(to) {                                             // every message up to `to`: [at, socket, text]
    const out = [], D = .03; to = Math.min(to, this.t1 + 600);
    for (;;) {
      const n = this.tape.next, pub = n && n.t <= this.t1 ? n.t + D : Infinity, hb = this.lastSent + 1; let at = Math.min(pub, hb); if (at > to) break;
      this.VT = at; const st = this.inFault('stall'), quiet = st != null && st < this.sc.secs, en = this.inFault('engine'), stopped = en != null && en < this.sc.secs;
      if (at === pub) {
        const w = this.tape.at(n.t), chain = !!this.sc.chain, row = chain ? this.chainFiles(w) : w; if (quiet || stopped) { this.lastSent = quiet ? this.lastSent : this.lastSent; if (hb <= at && !quiet) this.beat(out, at); else if (quiet) this.lastSent = Math.max(this.lastSent, at - 1); continue; }
        const s = chain ? this.chainState({...w, o: row}) : this.dress(row, at), h = {t: at, row, d: chain ? w.p.d : 0, s}; if (chain && row.f.agree) this.lastAgree = shift(row.f.agree, w.p.d);
        this.hist.push(h); if (this.hist.length > 8) this.hist.shift(); this.state = s; this.lastSent = at; this.n++;
        const text = JSON.stringify({...s, ...this.ages(at)}); this.bytes += text.length; out.push([at, 'state', text]); const r = this.ticks(s); if (r.length) out.push([at + .002, 'ticks', JSON.stringify({r, v: 1})]);
        if (this.obs) { this.writeFiles(h, at); const c1 = performance.now(); await this.obs.send(s, this.laptop(at)); this.obsMs = (this.obsMs || 0) + performance.now() - c1; const body = this.obs.read(); if (body && body !== this.evid.at(-1)?.body) { this.evid.push({at: at + .15, body}); if (this.evid.length > 12) this.evid.shift(); } }
      } else this.beat(out, at);
    }
    this.VT = Math.max(this.VT, to); return out;
  }
  beat(out, at) { this.lastSent = at; out.push([at, 'state', JSON.stringify({hb: 1, ...this.ages(at), engine_ok_s: this.state?.engine_ok_s})]); }
  writeFiles(h, t) { for (const n of ['nifty_breadth', 'agree', 'trade_card', ...LATE]) { const v = this.file(n, h, t), p = path.join(this.LIVE, n + '_' + PORT + '.json'); if (v == null) { if (this.wrote[n] !== null) fs.rmSync(p, {force: true}); this.wrote[n] = null; } else { const text = JSON.stringify(v); if (this.wrote[n] !== text && (n !== 'forecast_lab' || t - this.lab >= 15)) { this.wrote[n] = text; if (n === 'forecast_lab') this.lab = t; fs.writeFileSync(p, text); } } } }
  reply(p, t) {                                                   // a request of the page at its own second t (session time)
    const h = this.hist.filter(x => x.t <= t).at(-1) || this.hist[0], head = {'X-Apex-Build': '171.1'};
    if (p === '/api/instruments') return [200, this.tape.itemsText]; if (p === '/api/build') return [200, '{"label":"test server"}']; if (p === '/api/state') return h ? [200, JSON.stringify({...h.s, ...this.ages(t)})] : [503, ''];
    if (p === '/api/evidence') { head['X-Apex-Observer'] = this.obs && !this.obs.dead ? 'running' : 'unavailable'; if (!this.obs || this.obs.dead) return [503, '', head]; const e = this.evid.filter(x => x.at <= t).at(-1); if (!e) { head['X-Apex-Observer'] = 'starting'; return [404, '', head]; } return [200, e.body, head]; }
    const m = /^\/static\/live\/([a-z_]+?)(_\d+)?\.json$/.exec(p); if (m) { const v = this.file(m[1], h, t); return v == null ? [404, ''] : [200, JSON.stringify(v)]; }
    return null;
  }
  stop() { this.obs?.stop(); }
}
class Observer {                                                  // the project's own worker, its clock set to the publication's second and standing there
  constructor(S) {
    const box = path.join(S.dir, 'apex'); fs.mkdirSync(path.join(box, 'static'), {recursive: true}); fs.copyFileSync(path.join(ROOT, 'apex/session_evidence.cjs'), path.join(box, 'session_evidence.cjs')); for (const f of fs.readdirSync(STATIC)) if (/^insight-.*\.js$/.test(f)) fs.copyFileSync(path.join(STATIC, f), path.join(box, 'static', f));
    this.S = S; this.wait = []; this.seq = 0; this.p = spawn(process.execPath, ['--require', path.join(RIG, 'observer_shim.cjs'), path.join(box, 'session_evidence.cjs'), S.EVID, S.LIVE, '_' + PORT], {stdio: ['pipe', 'pipe', fs.openSync(path.join(S.dir, 'observer.log'), 'w')], env: {SystemRoot: process.env.SystemRoot, PATH: process.env.PATH, TEMP: process.env.TEMP, APEX_OBSERVER_NS: String(Date.now()) + '000000'}});
    try { import('node:os').then(os => os.setPriority(this.p.pid, os.constants.priority.PRIORITY_ABOVE_NORMAL)); } catch {}
    let buf = ''; this.p.stdout.on('data', d => { buf += d; let i; while ((i = buf.indexOf('\n')) >= 0) { buf = buf.slice(i + 1); this.wait.shift()?.(); } }); this.p.on('exit', () => { this.dead = true; for (const w of this.wait.splice(0)) w(); }); this.p.stdin.on('error', () => {});
  }
  async send(s, clock) { if (this.dead) return; this.seq += 2; await new Promise(ok => { this.wait.push(ok); this.p.stdin.write(`clock\t${clock + .06}\t0\n${this.seq}\t${JSON.stringify(s)}\n`); }); }
  read() { for (let i = 0; i < 3; i++) try { return fs.readFileSync(path.join(this.S.EVID, 'current.json'), 'utf8'); } catch {} return null; }
  stop() { this.dead = true; this.p.kill(); }
}
const TYPES = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.png': 'image/png', '.svg': 'image/svg+xml'};
http.createServer(async (req, res) => {
  const u = new URL(req.url, 'http://x'), p = decodeURIComponent(u.pathname), q = Object.fromEntries(u.searchParams), send = (code, body, type = 'application/json', more = {}) => { res.writeHead(code, {'Content-Type': type, 'Cache-Control': 'no-store', 'Access-Control-Expose-Headers': '*', ...more}); res.end(body); };
  try {
    if (p === '/k1/open') { sessions.get(q.sid)?.stop(); const S = new Session(q.sid, q); sessions.set(q.sid, S); say('open', q.sid, q.scenario, 'from', ist(S.start).slice(11, 19), 'true start', ist(S.t0).slice(11, 19), 'end', ist(S.t1).slice(11, 19)); return send(200, JSON.stringify({start: S.laptop(S.start), t0: S.laptop(S.t0), t1: S.laptop(S.t1), day: S.day, off: S.laptop(0)})); }
    if (p === '/k1/next') { const S = sessions.get(q.sid); if (!S) return send(410, ''); while (S.busy) await S.busy; let done; S.busy = new Promise(r => done = r); try { const c0 = performance.now(), r = await S.advance(Number(q.to) - S.laptop(0)); S.ms = (S.ms || 0) + performance.now() - c0; send(200, r.map(([a, k, t]) => (a + S.laptop(0)).toFixed(3) + '\t' + k + '\t' + t).join('\n'), 'text/plain'); } finally { S.busy = null; done(); } return; }
    if (p === '/k1/req') { const S = sessions.get(q.sid); const r = S?.reply(q.p, Number(q.t) - S.laptop(0)); if (r) return send(r[0], r[1], 'application/json', r[2] || {}); return send(404, ''); }
    if (p === '/k1/info') { const S = sessions.get(q.sid); return send(200, JSON.stringify(S ? {n: S.n, bytes: S.bytes, VT: ist(S.VT).slice(11, 21), evid: S.evid.length, serverMs: Math.round(S.ms), observerMs: Math.round(S.obsMs || 0)} : null)); }
    if (p === '/') { let html = fs.readFileSync(path.join(STATIC, 'index.html'), 'utf8'); return send(200, html.replace(/(<span id="buildStamp"[^>]*>)[^<]*/, '$1test server'), TYPES['.html']); }
    if (p.startsWith('/static/')) { const f = path.resolve(STATIC, '.' + p.slice(7)); if (!f.startsWith(STATIC) || !fs.existsSync(f) || !fs.statSync(f).isFile()) return send(404, ''); return send(200, fs.readFileSync(f), TYPES[path.extname(f)] || 'application/octet-stream'); }
    send(404, '');
  } catch (e) { say(p, e.stack); try { send(500, e.stack); } catch {} }
}).listen(PORT, '127.0.0.1', () => say('sim server on', PORT));
const stop = () => { for (const S of sessions.values()) S.stop(); process.exit(0); }; process.on('SIGINT', stop); process.on('SIGTERM', stop); process.on('uncaughtException', e => say('error', e.stack)); setTimeout(stop, Number(arg('minutes', '240')) * 60000);
