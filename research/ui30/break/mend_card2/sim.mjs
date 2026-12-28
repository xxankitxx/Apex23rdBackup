// K2: the rig's server (../../rig/server.mjs, same publications, same side files, same observer) with a clock that moves only when the page
// asks for its next second (idea and page clock: K1), plus faults: gateway down, engine restart, long feed gap, laptop clock moved, side files
// late / half written / of yesterday / standing still. Port 8871 only.   node sim.mjs --work DIR [--static DIR]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import {spawn} from 'node:child_process'; import {fileURLToPath} from 'node:url';
import {SCENARIOS} from '../../rig/scenarios.mjs'; import {patch} from '../../rig/patch.mjs'; import {Minutes} from '../../rig/minute.mjs';
const HERE0 = path.dirname(fileURLToPath(import.meta.url)), HERE = path.resolve(HERE0, '../K5'), ROOT = path.resolve(HERE, '../../../..'), RIG = path.resolve(HERE, '../../rig');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
const PORT = 8871, STATIC = path.resolve(arg('static', path.resolve(HERE, '../../../../apex/static'))), WORK = path.resolve(arg('work', path.join(HERE0, 'work/sim')));
const say = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
const LATE = ['indicators', 'premium_hold', 'side_watch', 'forecast_lab', 'money_map'];
const late = Object.fromEntries(LATE.map(n => { try { return [n, JSON.parse(fs.readFileSync(path.join(ROOT, 'apex/static/live', n + '.json'), 'utf8'))]; } catch { return [n, null]; } }));
const hms = (day, x) => Date.parse(day + 'T' + (x.length === 5 ? x + ':00' : x) + '+05:30') / 1000, ist = t => new Date((t + 19800) * 1000).toISOString();
const CLOSE = (() => { try { const d = JSON.parse(fs.readFileSync(path.join(ROOT, 'apex/static/live/nifty_breadth.json'), 'utf8')); return new Map(d.stocks.filter(x => x[4] > 0).map(x => [x[0], x[4]])); } catch { return new Map(); } })();
const MINE = {                                                      // windows built by build_tape.py from the same recorded day
  open:  {tape: 'pre', at: '09:00:00', to: '09:20:30', history: 0, say: 'page opened at 09:00, across 09:15'},
  close: {tape: 'close', at: '15:26:00', to: '15:45:40', history: 120, say: 'flat across 15:30 to the close'},
};
class Tape {
  constructor(name) { this.name = name; const own = path.join(HERE, 'tape', name); this.dir = fs.existsSync(path.join(own, 'head.json')) ? own : path.join(RIG, 'tape', name); const h = JSON.parse(fs.readFileSync(path.join(this.dir, 'head.json'), 'utf8')); this.items = h.items.items; this.reg = h.items; this.head = h; this.m = -1; this.row = null; this.next = null; }
  open(m) { this.m = m; this.lines = zlib.gunzipSync(fs.readFileSync(path.join(this.dir, this.head.minutes[m][1] + '.gz'))).toString('utf8').split('\n'); this.i = 0; }
  step() { if (this.i >= this.lines.length) { if (this.m + 1 >= this.head.minutes.length) return null; this.open(this.m + 1); }
    const r = JSON.parse(this.lines[this.i++]), o = this.made || {s: null, f: {}}; let f = o.f; if (r.f) { f = {...f}; for (const k in r.f) f[k] = patch(f[k], r.f[k]); }
    return this.made = {t: r.t, s: r.s ? patch(o.s, r.s) : o.s, f}; }
  at(t) { if (!this.row || t < this.row.t || this.head.minutes[this.m + 1] && t >= this.head.minutes[this.m + 1][0] + 60) { let m = 0; while (m + 1 < this.head.minutes.length && this.head.minutes[m + 1][0] <= t) m++; this.open(m); this.row = this.step(); this.next = this.step(); }
    while (this.next && this.next.t <= t) { this.row = this.next; this.next = this.step(); } return this.row; }
}
const REG2J = JSON.parse(fs.readFileSync(path.join(HERE, 'tape/reg2.json'), 'utf8')), REG2 = new Map(REG2J.items.map(x => [x.key, x.id]));
const EVENTS = fs.existsSync(path.join(HERE, 'tape/events.json')) ? JSON.parse(fs.readFileSync(path.join(HERE, 'tape/events.json'), 'utf8')) : null;      // the engine's own BOUGHT / SOLD / PREMIUM lines: the tapes have none
const REMARKS = fs.existsSync(path.join(HERE, 'tape/remarks.json')) ? JSON.parse(fs.readFileSync(path.join(HERE, 'tape/remarks.json'), 'utf8')) : null;      // the engine's own remarks of 24 December: the tapes have none
const sessions = new Map();
// plan: {gap:[[at,secs,feed?]], stall:[[at,secs]], engine:[[at,secs,restart?]], down:[[at,secs,observerSecs?]], clock:[[at,jump]], files:[[name|*,at,secs,how]], reg:[[at,shift]]}; `at` = seconds after the scenario's own start
class Session {
  constructor(id, q) {
    const c = this.sc = {...(SCENARIOS[q.scenario] || MINE[q.scenario] || SCENARIOS.held_win), name: q.scenario}; for (const k of ['src', 'at', 'to']) if (q[k]) c[k] = q[k]; for (const k of ['skew', 'pending']) if (q[k] != null && q[k] !== '') c[k] = Number(q[k]);
    if (q.observer === '0') c.observer = false; if (q.files === '0') c.files = false; if (q.stocks) c.stocks = Number(q.stocks);
    this.plan = {gap: [], stall: [], engine: [], down: [], clock: [], files: [], reg: [], ...(q.plan ? JSON.parse(q.plan) : {})};
    if (c.fault && !q.plan) this.plan[c.fault].push([c.after ?? 15, c.secs ?? 12]);
    this.id = id; const T = this.tape = new Tape(c.tape), day = this.day = T.head.day; this.t0 = hms(day, c.at); this.t1 = Math.min(hms(day, c.to), T.head.last); if (c.closed) c.shift = hms(day, '15:46:00') - this.t0;
    this.history = Math.min(Number(q.warm ?? c.history ?? 360), this.t0 - T.head.first); this.start = this.t0 - this.history; this.VT = this.start;
    this.minutes = new Minutes(ROOT, day, late); this.hist = []; this.evid = []; this.wrote = {}; this.lastSent = this.start; this.n = 0; this.log = []; this.marks = this.boundaries();
    this.dir = path.join(WORK, String(id)); fs.rmSync(this.dir, {recursive: true, force: true}); this.LIVE = path.join(this.dir, 'live'); this.EVID = path.join(this.dir, 'evidence'); fs.mkdirSync(this.LIVE, {recursive: true}); fs.mkdirSync(this.EVID, {recursive: true});
    if (c.observer !== false) this.obs = new Observer(this);
    T.at(this.start - .001); this.lab = -1e9;
  }
  boundaries() { const b = []; for (const [at, s] of this.plan.down) b.push([this.t0 + at, 'net', 'down'], [this.t0 + at + s, 'net', 'up']); for (const [at, s] of this.plan.stall) b.push([this.t0 + at, 'net', 'stall'], [this.t0 + at + s, 'net', 'flow']); for (const [at, j] of this.plan.clock) b.push([this.t0 + at, 'net', 'clock ' + j]); return b.sort((a, b) => a[0] - b[0]); }
  off(t = this.VT) { let o = (this.sc.skew || 0) + (this.sc.shift || 0); for (const [at, j] of this.plan.clock) if (t >= this.t0 + at) o += j; return o; }
  laptop(t = this.VT) { return t + this.off(t); }
  now(kind, t) { for (const x of this.plan[kind]) { const e = t - this.t0 - x[0]; if (e >= 0 && e < x[1]) return {e, x}; } return null; }        // the fault that is on at t
  after(kind, t) { let r = null; for (const x of this.plan[kind]) { const e = t - this.t0 - x[0]; if (e >= 0) r = {e, x}; } return r; }
  ages(t = this.VT) { const e = this.now('engine', t), g = this.now('gap', t); return {gateway_time_s: this.laptop(t), engine_age_ms: Math.round((e ? e.e * 1000 : 0) + 60), feed_age_ms: Math.round((g ? g.e * 1000 : 0) + 90)}; }
  dress(row, t) {                                                  // rig's dress(), then this file's own faults
    const c = this.sc; let s = c.closed ? row.s : this.minutes.publication(row.s, row.t);
    if (EVENTS && !(s.events || []).length) { const n = EVENTS.filter(x => x.m <= row.t).map(x => x.e).reverse().slice(0, 60); s = {...s, events: n}; }
    if (REMARKS && s.pos && !s.commentary) { const id = REMARKS.filter(x => x.t <= row.t + 1).at(-1)?.trade_id, items = REMARKS.filter(x => x.trade_id === id && x.t <= row.t).slice(-12).reverse(); s = {...s, commentary: {trade_id: id, verdict: null, items, review: null, entry_card: null, review_card: null, n_today: items.length, eval_ms: 0}}; }
    if (c.src && s.pos) { const p = {...s.pos, src: c.src, source_instance: c.src, exit_plan: 'source'}; if (!p.rules && c.src !== 'apex_edge' && c.src !== 'spot_orb45') p.rules = {book: 'council', sl_pct: 15, sl_px: +(p.entry * .85).toFixed(2), hold_s: 1800, clock_left_s: Math.max(0, 1800 - (p.hold_s || 0)), peak_pct: p.gain_peak_pct ?? null};
      const al = s.conductor?.alignment; s = {...s, pos: p, conductor: {...s.conductor, src: s.conductor?.src != null ? c.src : s.conductor?.src, alignment: al ? {...al, src: c.src, source_instance: c.src} : al}}; }
    if (c.pending && !s.pos) { const tr = this.tape.head.trades.find(x => x.t_in > row.t && x.t_in - row.t <= c.pending); if (tr) s = {...s, pos_pending: {key: tr.key, time: ist(tr.t_in - c.pending).slice(11, 19), why: tr.why, book: tr.src}}; }
    const G = this.after('gap', t);
    if (G) { const g = G.e, secs = G.x[1], silent = g < secs ? g : 0, n = this.plan.gap.filter(x => t >= this.t0 + x[0]).length;
      if (silent) { const older = x => x == null ? x : +(x + silent).toFixed(3); s = {...s, heroes: s.heroes.map(h => ({...h, age_s: older(h.age_s), depth_age_s: older(h.depth_age_s)})), eq: s.eq.map(e => ({...e, age_s: older(e.age_s)})), fut_age: older(s.fut_age), fut_trade_age_s: older(s.fut_trade_age_s), fut_depth_age_s: older(s.fut_depth_age_s), greek_age_s: older(s.greek_age_s)}; if (s.pos && silent > 5) s = {...s, pos: {...s.pos, mark_stale: true}}; if (G.x[2] && g >= 30) s = {...s, feed: G.x[2]}; }
      const on = secs > 3 && g > 3 && g < secs + 20, b = s.blackout || {};
      if (on) { const why = silent && G.x[2] && g >= 30 ? 'feed not live' : `feed silent: no quote on any instrument for ${Math.max(3, Math.min(g, secs)).toFixed(0)} s`; s = {...s, blackout: {...b, on: true, why, for_s: +(g - 3).toFixed(1), exits_ok: g >= secs, resume_in: g >= secs ? +(20 - (g - secs)).toFixed(1) : null, gaps_today: (b.gaps_today || 0) + n - 1}}; s.pos &&= {...s.pos, mark_stale: true}; if (s.conductor?.inputs) s = {...s, conductor: {...s.conductor, inputs: {...s.conductor.inputs, paused: true}}}; }
      else if (secs > 3) s = {...s, blackout: {...b, gaps_today: (b.gaps_today || 0) + (g >= secs + 20 ? n : n - 1)}}; }
    const E = this.after('engine', t);                             // apex/engine/guard.py: a started engine begins paused, 20 s of clean quotes lift it; the kept price stands meanwhile
    if (E && E.x[2] && E.e >= E.x[1] && E.e < E.x[1] + 20) { const g = E.e - E.x[1], b = s.blackout || {}; s = {...s, blackout: {...b, on: true, why: 'starting', for_s: 0, exits_ok: true, resume_in: +(20 - g).toFixed(1), gaps_today: 0, outages_today: 0}, last_reason: null}; if (s.pos) s = {...s, pos: {...s.pos, mark_stale: true, last: this.keptLast ?? s.pos.last, win_chance: null}}; if (s.conductor?.inputs) s = {...s, conductor: {...s.conductor, inputs: {...s.conductor.inputs, paused: true}}}; }
    if (this.newReg(t)) { const id = (key, old) => REG2.get(key) ?? old; s = {...s, heroes: s.heroes.map(h => ({...h, id: id(`NIFTY|OPT|${s.w0}|${Math.round(h.strike)}|${h.rr}`, h.id)}))}; if (s.pos) s = {...s, pos: {...s.pos, id: id(s.pos.key, s.pos.id)}}; }
    const k = this.off(t) - (c.shift || 0);
    if (k) { const ahead = x => x == null || x + k < 0 ? null : +(x + k).toFixed(3); s = {...s, health: {...s.health, lag_s: s.health?.lag_s == null ? null : +(s.health.lag_s + k).toFixed(1)}, fut_trade_age_s: ahead(s.fut_trade_age_s), eq: s.eq.map(e => ({...e, age_s: ahead(e.age_s)}))}; s = this.stamps(s, k, t); }
    if (c.closed) s = {...s, phase: 'CLOSED', now: s.now.slice(0, 11) + ist(t + c.shift).slice(11, 19), published_s: row.t + c.shift, pos: null, pos_pending: null};
    return s;
  }
  stamps(s, k, t) {                                                // the laptop's clock moved: what was stamped before a jump keeps its old stamp
    const base = this.sc.skew || 0, kAt = x => { let o = base; for (const [at, j] of this.plan.clock) if (x >= this.t0 + at) o += j; return o; };
    const move = (o, ks) => { if (!o) return o; const x = {...o}; for (const q of ks) if (Number.isFinite(x[q])) x[q] += kAt(x[q]); return x; };
    const out = {...s, published_s: s.published_s + k, engine_ok_s: s.engine_ok_s + k, now: ist(s.published_s + k).slice(0, 19).replace('T', ' '), chain_stamp_s: s.chain_stamp_s == null ? null : s.chain_stamp_s + kAt(s.chain_stamp_s), pos: move(s.pos, ['t_in', 'trigger_t', 'pressure_at']), trades: (s.trades || []).map(x => move(x, ['t_in', 't_out', 'trigger_t', 'exit_trigger_t']))};
    if (s.conductor?.alignment) out.conductor = {...s.conductor, alignment: move(s.conductor.alignment, ['t_in', 'trigger_t'])}; if (s.forecast?.t) out.forecast = {...s.forecast, t: s.forecast.t + k}; if (s.voice?.t) out.voice = {...s.voice, t: s.voice.t + k, time: ist(s.voice.t + k).slice(11, 19)};
    return out;
  }
  basket(v, spot) {
    if (this.sc.stocks === 18 || !(spot > 0)) return v; this.fills ??= new WeakMap(); let x = this.fills.get(v); if (x) return x; let fresh = 0, w = 0; const at = Math.floor(v.made);
    const stocks = v.stocks.map((r, i) => { const c = CLOSE.get(r[0]); const n = r[4] == null && c && i % 9 ? [r[0], r[1], r[2], at - 1 - i % 3, +(c * (1 + (spot / this.spot0 - 1) * (.6 + (i % 5) * .2))).toFixed(2)] : r; if (n[4] != null && v.made - n[3] <= 10) { fresh++; w += n[1]; } return n; });
    this.fills.set(v, x = {...v, stocks, fresh, receiving: fresh, fresh_weight: +w.toFixed(6), status: fresh >= 50 ? 'Streaming' : 'Partial cash coverage'}); return x;
  }
  fileFault(name, t) { let r = null; for (const [n, at, secs, how] of this.plan.files) if ((n === '*' || n.split(',').includes(name)) && t >= this.t0 + at && t < this.t0 + at + secs) r = {how, from: this.t0 + at}; return r; }
  file(name, h, t) {
    if (this.sc.files === false || !h) return null; const F = this.fileFault(name, t);
    if (F?.how === 'none') return null;
    if (F?.how === 'still') { const k = this.kept ??= {}; if (!k[name + F.from]) k[name + F.from] = this.file0(name, h.row, t); return k[name + F.from]; }                     // the writer stopped: the file stays as it was
    let v = this.file0(name, h.row, t); if (v == null) return null;
    if (F?.how === 'yesterday') { const prev = '2026-12-23', w = {...v}; if ('day' in w) w.day = prev; if ('date' in w) w.date = prev; if (Number.isFinite(w.made)) w.made -= 86400; if (Number.isFinite(w.t) && w.t > 1e9) w.t -= 86400; if (w.trade) w.trade = {...w.trade, ...(Number.isFinite(w.trade.t_in) ? {t_in: w.trade.t_in - 86400} : {})}; return w; }
    return v;
  }
  file0(name, row, t) {
    const k = this.off(t) - (this.sc.shift || 0), sh = (this.sc.closed ? this.sc.shift : 0) + k, day = this.day, hm = ist(t + sh).slice(11, 19); let v = row.f[name];
    if (name === 'nifty_breadth' && v) { this.spot0 ??= row.s.spot; v = this.basket(v, row.s.spot); }
    const held = row.s.pos; if (v?.trade && held && Math.abs(v.trade.t_in - held.t_in) < .001 && v.trade.t_in !== held.t_in) v = {...v, trade: {...v.trade, t_in: held.t_in}};
    if (v && (name !== 'money_map' || v.ok)) { if (!sh && !this.sc.src) return v; v = {...v}; if (Number.isFinite(v.made)) v.made += sh; if (v.trade) { const st = this.sc.skew || 0; v.trade = {...v.trade, ...(Number.isFinite(v.trade.t_in) ? {t_in: v.trade.t_in + st} : {}), ...(this.sc.src ? {book: this.sc.src} : {})}; } return v; }
    if (!this.sc.closed) { const m = this.minutes; return name === 'side_watch' ? m.side_watch(row.t, sh) : name === 'premium_hold' ? m.premium_hold(row.t, sh) : name === 'forecast_lab' ? m.forecast_lab(t, sh) : null; }
    v = late[name]; if (!v) return null; const min = Math.floor((t + sh) / 60) * 60;
    if (name === 'indicators') return {...v, day, t: hm.slice(0, 5), made: min}; if (name === 'premium_hold') return {...v, day, t: hm.slice(0, 5)}; if (name === 'side_watch') return {...v, day, t: hm.slice(0, 5), made: min}; if (name === 'money_map') return {...v, day, t: hm.slice(0, 5)}; if (name === 'forecast_lab') return {...v, t: t + sh, now: hm, ...(v.ok === false ? {date: day} : {day})}; return null;
  }
  ticks(s, all) {
    const now = [], seen = all ? new Map() : this.seen ||= new Map(), items = this.tape.items, add = (id, ...v) => { const k = JSON.stringify(v); if (all || seen.get(id) !== k) { seen.set(id, k); now.push([id, ...v, 90]); } }, mid = h => h.bid && h.ask ? Math.round((h.bid + h.ask) * 10) / 20 : null;
    for (const h of s.heroes || []) add(h.id, mid(h), h.bid, h.ask, h.bqty, h.aqty, h.ttq, null); for (const e of s.eq || []) if (e.ltp) add(e.id, e.ltp, e.ltp, e.ltp, 0, 0, 0, null);
    const id = k => items.find(x => x.key === k)?.id; if (s.fut_ltp) add(id('NIFTY|FUT'), s.fut_ltp, s.fut_bid, s.fut_ask, 0, 0, s.fut_book?.ttq ?? 0, null); if (s.spot) add(id('NIFTY|SPOT'), s.spot, s.spot, s.spot, 0, 0, 0, null);
    if (s.pos && !(s.heroes || []).some(h => h.id === s.pos.id)) add(s.pos.id, s.pos.last, s.pos.last - .1, s.pos.last + .1, 0, 0, 0, null); return now;
  }
  push(at, kind, text) { this.log.push([at, kind, text]); if (this.log.length > 400) this.log.splice(0, 100); }
  async advance(to) {
    const D = .03; to = Math.min(to, this.t1 + 900);
    for (;;) {
      const n = this.tape.next, pub = n && n.t <= this.t1 ? n.t + D : Infinity, hb = this.lastSent + 1, mk = this.marks[0]?.[0] ?? Infinity; let at = Math.min(pub, hb, mk); if (at > to) break;
      this.VT = at;
      if (at === mk) { const m = this.marks.shift(); this.push(at, m[1], m[2]); if (m[2] === 'down') { this.obs?.stop(); this.obsUp = Infinity; this.evid = []; } if (m[2] === 'up') { this.lastSent = at - 1.001; this.obsUp = at + (this.plan.down.at(-1)[2] ?? 1.5); if (this.sc.observer !== false) this.obs = new Observer(this, true); } if (m[2] === 'flow') this.lastSent = at - 1.001; continue; }
      const quiet = this.now('stall', at), dn = this.now('down', at), stopped = this.now('engine', at), mute = quiet || dn;
      if (at === pub) {
        const w = this.tape.at(n.t), g = this.now('gap', at); if (dn || stopped) { if (!mute && hb <= at) this.beat(at); else if (mute) this.lastSent = at; if (stopped) continue; }
        if (quiet) { this.lastSent = at; }
        if (!g) this.keep = w; const src = g && this.keep ? {t: w.t, f: this.keep.f, s: {...this.keep.s, now: w.s.now, published_s: w.s.published_s, engine_ok_s: w.s.engine_ok_s, pos: this.keep.s.pos ? {...this.keep.s.pos, hold_s: w.s.pos?.hold_s ?? this.keep.s.pos.hold_s} : null}} : w;
        const s = this.dress(src, at), h = {t: at, row: src, s}; if (s.pos && !s.pos.mark_stale) this.keptLast = s.pos.last;
        this.hist.push(h); if (this.hist.length > 12) this.hist.shift(); this.state = s; this.n++;
        if (!mute) { this.lastSent = at; this.push(at, 'state', JSON.stringify({...s, ...this.ages(at)})); const r = this.ticks(s); if (r.length && !g) this.push(at + .002, 'ticks', JSON.stringify({r, v: this.regv(at)})); }
        this.writeFiles(h, at);
        if (this.obs && !dn) { await this.obs.send(s, this.laptop(at)); const body = this.obs.read(); if (body && body !== this.evid.at(-1)?.body) { this.evid.push({at: at + .15, body}); if (this.evid.length > 12) this.evid.shift(); } }
      } else if (mute) this.lastSent = at; else this.beat(at);
    }
    this.VT = Math.max(this.VT, to);
  }
  newReg(t) { return this.plan.reg.some(x => t >= this.t0 + x[0]); }                       // the system was started again: the list of 24 December 12:50, other options under the same numbers
  regv(t) { return this.tape.reg.version + (this.newReg(t) ? this.plan.reg[0][1] || 0 : 0); }
  beat(at) { this.lastSent = at; this.push(at, 'state', JSON.stringify({hb: 1, ...this.ages(at), engine_ok_s: this.state?.engine_ok_s})); }
  hello(kind, t) { const h = this.hist.filter(x => x.t <= t).at(-1); if (!h) return null; return kind === 'state' ? JSON.stringify({...h.s, ...this.ages(t)}) : JSON.stringify({r: this.ticks(h.s, true), v: this.regv(t)}); }
  writeFiles(h, t) { for (const n of ['nifty_breadth', 'agree', 'trade_card', ...LATE]) { const v = this.file(n, h, t), p = path.join(this.LIVE, n + '_' + PORT + '.json'); if (v == null) { if (this.wrote[n] !== null) fs.rmSync(p, {force: true}); this.wrote[n] = null; } else { const F = this.fileFault(n, t); let text = JSON.stringify(v); if (F?.how === 'half') text = text.slice(0, text.length >> 1); if (this.wrote[n] !== text && (n !== 'forecast_lab' || t - this.lab >= 15)) { this.wrote[n] = text; if (n === 'forecast_lab') this.lab = t; fs.writeFileSync(p, text); } } } }
  reply(p, t) {
    if (this.now('down', t)) return ['fail']; const st = this.now('stall', t); if (st) return ['hang', this.laptop(this.t0 + st.x[0] + st.x[1])];
    const h = this.hist.filter(x => x.t <= t).at(-1) || this.hist[0], head = {'X-Apex-Build': '171.1'};
    if (p === '/api/instruments') return [200, JSON.stringify(this.newReg(t) ? {...REG2J, version: this.regv(t)} : this.tape.reg)]; if (p === '/api/build') return [200, '{"label":"test server"}']; if (p === '/api/state') return h ? [200, JSON.stringify({...h.s, ...this.ages(t)})] : [503, ''];
    if (p === '/api/evidence') { const starting = this.obsUp && t < this.obsUp; head['X-Apex-Observer'] = starting ? 'starting' : this.obs && !this.obs.dead ? 'running' : 'unavailable'; if (starting || !this.obs || this.obs.dead) return [503, '', head]; const e = this.evid.filter(x => x.at <= t).at(-1); if (!e) { head['X-Apex-Observer'] = 'starting'; return [404, '', head]; } return [200, e.body, head]; }
    const m = /^\/static\/live\/([a-z_]+?)(_\d+)?\.json$/.exec(p); if (m) { const v = this.file(m[1], h, t); if (v == null) return [404, '']; const F = this.fileFault(m[1], t), x = JSON.stringify(v); return [200, F?.how === 'half' ? x.slice(0, x.length >> 1) : x, {'X-K5-Late': F && /^late/.test(F.how) ? String(1000 * Number(F.how.slice(4))) : '0'}]; }
    return null;
  }
  stop() { this.obs?.stop(); }
}
class Observer {
  constructor(S, again) {
    const box = path.join(S.dir, 'apex'); if (!again) { fs.mkdirSync(path.join(box, 'static'), {recursive: true}); fs.copyFileSync([path.join(path.dirname(STATIC), 'session_evidence.cjs'), path.join(ROOT, 'apex/session_evidence.cjs')].find(f => fs.existsSync(f)), path.join(box, 'session_evidence.cjs')); for (const f of fs.readdirSync(STATIC)) if (/^insight-.*\.js$/.test(f)) fs.copyFileSync(path.join(STATIC, f), path.join(box, 'static', f)); }
    else fs.rmSync(path.join(S.EVID, 'current.json'), {force: true});
    this.S = S; this.wait = []; this.seq = 0; this.p = spawn(process.execPath, ['--require', path.join(RIG, 'observer_shim.cjs'), path.join(box, 'session_evidence.cjs'), S.EVID, S.LIVE, '_' + PORT], {stdio: ['pipe', 'pipe', fs.openSync(path.join(S.dir, 'observer.log'), 'a')], env: {SystemRoot: process.env.SystemRoot, PATH: process.env.PATH, TEMP: process.env.TEMP, APEX_OBSERVER_NS: String(Date.now()) + '000000'}});
    let buf = ''; this.p.stdout.on('data', d => { buf += d; let i; while ((i = buf.indexOf('\n')) >= 0) { buf = buf.slice(i + 1); this.wait.shift()?.(); } }); this.p.on('exit', () => { this.dead = true; for (const w of this.wait.splice(0)) w(); }); this.p.stdin.on('error', () => {});
  }
  async send(s, clock) { if (this.dead) return; this.seq += 2; await new Promise(ok => { this.wait.push(ok); this.p.stdin.write(`clock\t${clock + .06}\t0\n${this.seq}\t${JSON.stringify(s)}\n`); }); }
  read() { for (let i = 0; i < 3; i++) try { return fs.readFileSync(path.join(this.S.EVID, 'current.json'), 'utf8'); } catch {} return null; }
  stop() { this.dead = true; this.p.kill(); for (const w of this.wait.splice(0)) w(); }
}
const TYPES = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.png': 'image/png', '.svg': 'image/svg+xml'};
http.createServer(async (req, res) => {
  const u = new URL(req.url, 'http://x'), p = decodeURIComponent(u.pathname), q = Object.fromEntries(u.searchParams), send = (code, body, type = 'application/json', more = {}) => { res.writeHead(code, {'Content-Type': type, 'Cache-Control': 'no-store', 'Access-Control-Expose-Headers': '*', ...more}); res.end(body); };
  try {
    const S = q.sid ? sessions.get(q.sid) : null;
    if (p === '/k5/open') { S?.stop(); const N = new Session(q.sid, q); sessions.set(q.sid, N); say('open', q.sid, q.scenario, q.plan || '', 'from', ist(N.start).slice(11, 19), 'true start', ist(N.t0).slice(11, 19), 'end', ist(N.t1).slice(11, 19)); return send(200, JSON.stringify({start: N.start, t0: N.t0, t1: N.t1, day: N.day})); }
    if (p === '/k5/next') { if (!S) return send(410, ''); while (S.busy) await S.busy; let done; S.busy = new Promise(r => done = r); try { const from = Number(q.from), to = Number(q.to); await S.advance(to); send(200, S.log.filter(x => x[0] > from && x[0] <= to).map(x => x[0].toFixed(3) + '\t' + x[1] + '\t' + x[2]).join('\n'), 'text/plain'); } finally { S.busy = null; done(); } return; }   // true (exchange) time on this line; the page adds the laptop's offset
    if (p === '/k5/off') return send(200, String(S ? S.off(Number(q.t)) : 0));
    if (p === '/k5/hello') { const x = S?.hello(q.kind, Number(q.t)); return x ? send(200, x) : send(204, ''); }
    if (p === '/k5/req') { const r = S?.reply(q.p, Number(q.t)); if (!r) return send(404, ''); if (r[0] === 'fail') return send(200, '', 'text/plain', {'X-K5-Net': 'fail'}); if (r[0] === 'hang') return send(200, '', 'text/plain', {'X-K5-Net': 'hang'}); return send(r[0], r[1], 'application/json', r[2] || {}); }
    if (p === '/k5/info') return send(200, JSON.stringify(S ? {n: S.n, VT: ist(S.VT).slice(11, 21), evid: S.evid.length, obs: S.obs ? S.obs.dead ? 'dead' : 'running' : 'none'} : null));
    if (p === '/k5/truth') { const h = S?.hist.filter(x => x.t <= Number(q.t)).at(-1); return send(200, JSON.stringify(h ? {t: h.t, s: h.s} : null)); }
    if (p === '/k5/close') { S?.stop(); sessions.delete(q.sid); return send(200, '{}'); }
    if (p.startsWith('/k5fonts/')) { const f = path.join(HERE, 'fonts', path.basename(p)); return fs.existsSync(f) ? send(200, fs.readFileSync(f), f.endsWith('.css') ? 'text/css' : 'font/woff2') : send(404, ''); }
    if (p === '/') { let html = fs.readFileSync(path.join(STATIC, 'index.html'), 'utf8').replace(/<link rel="preconnect"[^>]*>\s*/g, '').replace(/<link href="https:\/\/fonts[^>]*>/, 'nofont' in q ? '' : '<link href="/k5fonts/fonts.css" rel="stylesheet">'); return send(200, html.replace(/(<span id="buildStamp"[^>]*>)[^<]*/, '$1test server'), TYPES['.html']); }
    if (p.startsWith('/static/')) { const f = path.resolve(STATIC, '.' + p.slice(7)); if (!f.startsWith(STATIC) || !fs.existsSync(f) || !fs.statSync(f).isFile()) return send(404, ''); return send(200, fs.readFileSync(f), TYPES[path.extname(f)] || 'application/octet-stream'); }
    send(404, '');
  } catch (e) { say(p, e.stack); try { send(500, e.stack); } catch {} }
}).listen(PORT, '127.0.0.1', () => say('sim server on', PORT, STATIC));
const stop = () => { for (const S of sessions.values()) S.stop(); process.exit(0); }; process.on('SIGINT', stop); process.on('SIGTERM', stop); process.on('uncaughtException', e => say('error', e.stack)); setTimeout(stop, Number(arg('minutes', '240')) * 60000);
