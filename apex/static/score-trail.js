// The moving total of a held trade, from the purchase to now: keeps the history and draws the line. DISPLAY ONLY.
// It computes no score: push() is given the page's own total with the engine's publication time. The line shows what was
// received; nothing is averaged, eased or filled in, and a break in the feed stays a break in the line.
// "Since the purchase" is counted from the first total with the held readings in it: three readings exist only for a held
// trade, and their joining moves the average with no move in the market.
(function (root) {
  'use strict';
  const CFG = Object.freeze({
    cap: 400,        // pieces kept for the whole trade; when full, a piece doubles in width (1 s, 2 s, 4 s ...)
    back: 60,        // the arrow compares with the total this many seconds ago
    slack: 6,        // ... and accepts a reading at most this much older than that
    still: 3,        // a change of less than this many points is "steady"
    gap: 5,          // no reading for longer than this breaks the line
    flash: 5,        // a step of at least this many points, with the same number of answers, lights the number once
    save: 5,         // seconds between two saves
    settle: 20,      // the held readings get this long to join; then the count starts with what has answered
    late: 10,        // first total later than this after the purchase: "since the purchase" may not be claimed
    once: 1.5,       // the first full total this soon after the purchase is the one at the purchase
    old: 5,          // no reading for this long: the line is drawn as old
    store: 'apex.scoreTrail.v2', bytes: 60000
  });
  const num = x => typeof x === 'number' && Number.isFinite(x);
  const good = t => num(t) && t >= -100 && t <= 100;
  const count = n => Number.isSafeInteger(n) && n >= 0 && n <= 20;
  const R = v => Math.round(v) + 0;

  function create(opt = {}) {
    const store = opt.store === undefined ? safeStore() : opt.store, clock = opt.clock || (() => root.performance.now() / 1000);
    let t = null, seen = null, saved = -Infinity;
    const fresh = (key, tin) => ({ key, tin, w: 1, b: [], r: [], open: null, first: null, last: null, hi: null, lo: null, step: 0 });
    // A piece is [second since the purchase, first, lowest, highest, last, second of its last reading].
    function piece(at, v) {
      const s = at - t.tin, i = Math.floor(s / t.w) * t.w, e = t.b[t.b.length - 1];
      if (e && e[0] === i) { e[2] = Math.min(e[2], v); e[3] = Math.max(e[3], v); e[4] = v; e[5] = s; }
      else t.b.push([i, v, v, v, v, s]);
      while (t.b.length > CFG.cap) widen();
    }
    function widen() {
      t.w *= 2; const out = [];
      for (const e of t.b) {
        const i = Math.floor(e[0] / t.w) * t.w, p = out[out.length - 1];
        if (p && p[0] === i) { p[2] = Math.min(p[2], e[2]); p[3] = Math.max(p[3], e[3]); p[4] = e[4]; p[5] = e[5]; }
        else out.push([i, e[1], e[2], e[3], e[4], e[5]]);
      }
      t.b = out;
    }
    // One real total. key: contract and fill. tin: second of the purchase. at: publication time. whole: every held reading
    // has answered. False = not taken.
    function push(p) {
      if (!p || typeof p.key !== 'string' || !num(p.tin) || !num(p.at) || !good(p.total) || !count(p.n) || !count(p.of) || p.at < p.tin) return false;
      if (!t || t.key !== p.key) { t = restore(p.key, p.at) || fresh(p.key, p.tin); seen = null; saved = -Infinity; }
      if (t.last && p.at < t.last.at) return false;          // an older publication never moves the number back
      const again = !!t.last && p.at === t.last.at, was = t.last;
      const now = { at: p.at, v: p.total, n: p.n, of: p.of };
      t.step = again ? t.step : was && was.n === p.n && p.at - was.at <= CFG.gap ? R(p.total) - R(was.v) : 0;
      t.open ??= p.at; t.last = now; seen = clock();
      if (!t.first && (p.whole === true || p.at - t.open >= CFG.settle)) { t.first = now; t.hi = now; t.lo = now; }
      else if (t.first && again && t.first.at === p.at) { t.first = now; t.hi = now; t.lo = now; }
      if (again) t.r[t.r.length - 1] = [p.at, p.total, p.n]; else t.r.push([p.at, p.total, p.n]);
      while (t.r.length && t.r[0][0] < p.at - CFG.back - CFG.slack) t.r.shift();
      if (t.first) { if (p.total > t.hi.v) t.hi = now; if (p.total < t.lo.v) t.lo = now; }
      piece(p.at, p.total);
      if (seen - saved >= CFG.save) save();
      return true;
    }
    // After a reload, before any new total (or after the sale): the stored line of this trade, marked old.
    function load(key, at) {
      if (t && t.key === key) return true;
      const j = typeof key === 'string' ? restore(key, num(at) ? at : Infinity) : null;
      if (j) { t = j; seen = null; saved = -Infinity; }
      return !!j;
    }
    function save() {
      if (!t || !t.last || !store) return false;
      saved = clock();
      const q = v => Math.round(v * 10) / 10, m = x => x && [x.at, x.v, x.n, x.of];
      try {
        const s = JSON.stringify({ v: 2, key: t.key, tin: t.tin, w: t.w, p: t.open, f: m(t.first), l: m(t.last), h: m(t.hi), o: m(t.lo), b: t.b.map(e => [e[0], q(e[1]), q(e[2]), q(e[3]), q(e[4]), q(e[5])]), r: t.r.map(e => [e[0], q(e[1]), e[2]]) });
        if (s.length > CFG.bytes) return false;
        store.setItem(CFG.store, s); return true;
      } catch { return false; }                              // private window or full storage: memory only
    }
    function restore(key, at) {
      if (!store) return null;
      try {
        const j = JSON.parse(store.getItem(CFG.store) || 'null');
        if (!j || j.v !== 2 || j.key !== key || !num(j.tin)) return null;
        const tin = j.tin, m = a => Array.isArray(a) && a.length === 4 && num(a[0]) && a[0] >= tin && a[0] <= at && good(a[1]) && count(a[2]) && count(a[3]) ? { at: a[0], v: a[1], n: a[2], of: a[3] } : null;
        if (!Number.isSafeInteger(Math.log2(j.w)) || !Array.isArray(j.b) || !Array.isArray(j.r) || !j.b.length || j.b.length > CFG.cap || j.r.length > 400) return null;
        const l = m(j.l), f = m(j.f), h = m(j.h), o = m(j.o);
        if (!l || !num(j.p) || j.p < tin || j.p > l.at || j.f && (!f || !h || !o || f.at > l.at)) return null;
        let p = -1;
        for (const e of j.b) { if (!Array.isArray(e) || e.length !== 6 || !num(e[0]) || !num(e[5]) || e[0] <= p || e[5] < e[0] || tin + e[5] > at + 1 || !e.slice(1, 5).every(good)) return null; p = e[0]; }
        if (!j.r.every(e => Array.isArray(e) && num(e[0]) && good(e[1]) && count(e[2]) && e[0] <= at)) return null;
        return { ...fresh(key, tin), w: j.w, b: j.b, r: j.r, open: j.p, first: f, last: l, hi: h, lo: o };
      } catch { return null; }
    }
    // Everything the drawing needs, from kept readings only. A missing comparison is null, never a guess.
    function view(key) {
      if (!t || !t.last || key !== undefined && key !== t.key) return null;
      const L = t.last, F = t.first, age = seen == null ? null : Math.max(0, clock() - seen);
      let then = null; for (const e of t.r) if (e[0] <= L.at - CFG.back) then = e; else break;
      if (then && (L.at - then[0] > CFG.back + CFG.slack || !F || then[0] < F.at)) then = null;
      return { key: t.key, total: R(L.v), n: L.n, of: L.of, at: L.at, age, old: age == null || age > CFG.old, step: t.step,
        back: then ? R(L.v) - R(then[1]) : null, backN: then ? then[2] : null, held: L.at - t.tin,
        start: F && { v: R(F.v), n: F.n, full: F.n === F.of, at: F.at, atStart: t.open - t.tin <= CFG.late, change: R(L.v) - R(F.v) },
        hi: t.hi && { v: R(t.hi.v), at: t.hi.at }, lo: t.lo && { v: R(t.lo.v), at: t.lo.at }, w: t.w, b: t.b, tin: t.tin };
    }
    return { push, load, save, view, clear() { t = null; seen = null; } };
  }
  function safeStore() { try { return root.localStorage; } catch { return null; } }

  // ---- drawing -------------------------------------------------------------------------------------------------------
  const PAD = 7, INK = { good: '#3ddc97', mid: '#ffc24b', bad: '#ff6b5e', old: '#b9cdd8', ink: '#e2edf3', deep: '#0a1721' };
  const sg = v => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v), colour = v => v >= 20 ? 'good' : v <= -20 ? 'bad' : 'mid';
  const two = n => (n < 10 ? '0' : '') + n, hm = at => { const s = Math.floor(at + 19800) % 86400; return two(Math.floor(s / 3600)) + ':' + two(Math.floor(s / 60) % 60); };   // Indian time on any laptop
  // Same distance above and below zero, in whole steps, so a small move never looks big and the zero line never moves alone.
  const reach = v => { let m = 0; for (const e of v.b) m = Math.max(m, Math.abs(e[2]), Math.abs(e[3])); return m > 80 ? 100 : m > 60 ? 80 : m > 40 ? 60 : 40; };
  // The words of the line, apart from the drawing so that they can be tested. final: the trade is sold.
  function words(v, final) {
    if (!v) return { since: '', plain: '', way: 0, back: final ? 'No line was kept' : 'Waiting for a trade score', dir: 0, ends: '', x0: '', x1: '' };
    const s = v.start, way = s ? Math.sign(s.change) : 0;
    // One arrow on this line, the last minute (`back`). The change since the purchase is a plain signed number beside it (`plain`), with no arrow and
    // no colour, so the two can never point two ways. `since` is the whole sentence, with the total it started from: it stands under the pointer.
    const plain = !s ? 'Waiting for all the answers' : (sg(s.change) || '0') + (!s.atStart ? ' since ' + hm(s.at) : s.at - v.tin <= CFG.once ? ' since bought' : s.full ? ' since the first full score' : ' since the first score');
    const since = !s ? plain : (way ? plain : plain.replace(/^0/, 'No change')) + ' (was ' + (sg(s.v) || '0') + (s.n !== v.n ? ' on ' + s.n + ' answers' : '') + ')';
    const quiet = final || v.old || v.back == null, dir = quiet || Math.abs(v.back) < CFG.still ? 0 : Math.sign(v.back);
    // A tab may have opened well into an existing trade. With too few
    // comparable samples, describe the chart, not a new account event.
    const back = final ? 'Final' : v.old ? 'No new total' : v.back == null ?
      (v.held <= CFG.late ? 'Just bought' : 'No 1 min comparison') :
      dir ? `${dir > 0 ? '▲' : '▼'} ${Math.abs(v.back)} in the last minute` : '● Steady for a minute';
    const range = v.observed;
    return { since, plain, way, back, dir, ends: range ? `high ${sg(range.high)} · low ${sg(range.low)}` : s ? `high ${sg(v.hi.v)} · low ${sg(v.lo.v)}` : '',
      long: range ? `${since}. Observed from ${range.from}. Highest ${sg(range.high)} at ${range.highAt}, lowest ${sg(range.low)} at ${range.lowAt}.` :
        s ? `${since}. Highest ${sg(v.hi.v)} at ${hm(v.hi.at)}, lowest ${sg(v.lo.v)} at ${hm(v.lo.at)}.${s.atStart ? '' : ' The page was opened after the purchase, so the count starts at ' + hm(s.at) + '.'}` : '',
      x0: 'bought ' + hm(v.tin), x1: (v.old || final ? 'last ' : 'now ') + hm(v.at) };
  }
  // A canvas: no page layout is touched, so a line of 400 pieces costs the page one bitmap.
  function plot(g, wide, high, v, k, final) {
    const span = Math.max(120, v.held), x = s => PAD + s / span * (wide - 2 * PAD), y = z => PAD + (k - z) * (high - 2 * PAD) / (2 * k), hole = Math.max(CFG.gap, 2 * v.w);
    const from = v.start ? v.start.at - v.tin : Infinity;
    g.clearRect(0, 0, wide, high);
    g.globalAlpha = .1; g.fillStyle = INK.good; g.fillRect(PAD, y(k), wide - 2 * PAD, y(20) - y(k)); g.fillStyle = INK.bad; g.fillRect(PAD, y(-20), wide - 2 * PAD, y(-k) - y(-20)); g.globalAlpha = 1;
    g.strokeStyle = INK.old; g.lineWidth = 1; g.setLineDash([3, 4]); g.beginPath(); g.moveTo(PAD, y(0)); g.lineTo(wide - PAD, y(0)); g.stroke(); g.setLineDash([]);
    const c = v.old && !final ? INK.old : INK[colour(v.total)];
    // Before the held readings joined: a thin dotted line. After: the solid one.
    const run = (style, wideLine, dash, keep) => {
      g.strokeStyle = style; g.lineWidth = wideLine; g.lineJoin = 'round'; g.setLineDash(dash); g.beginPath(); let prev = null;
      for (const e of v.b) {
        if (!keep(e)) continue;
        const m = x((e[0] + e[5]) / 2);
        if (prev == null || e[0] - prev > hole) g.moveTo(x(e[0]), y(e[1])); else g.lineTo(x(e[0]), y(e[1]));
        if (e[2] < e[1] && e[2] < e[4]) g.lineTo(m, y(e[2])); if (e[3] > e[1] && e[3] > e[4]) g.lineTo(m, y(e[3]));
        g.lineTo(x(e[5]), y(e[4])); prev = e[5];
      }
      g.stroke(); g.setLineDash([]);
    };
    run(INK.old, 1.5, [1, 4], e => e[0] <= from); run(c, 2, [], e => e[5] >= from);
    const dot = (s, z, fill, edge, r) => { g.beginPath(); g.arc(x(s), y(z), r, 0, 7); g.fillStyle = fill; g.fill(); g.strokeStyle = edge; g.lineWidth = 3; g.stroke(); };
    if (v.start) dot(from, v.start.v, INK.deep, INK.ink, 4.5);
    if (final || v.old) dot(v.held, v.total, INK.deep, c, 4.5); else dot(v.held, v.total, c, INK.deep, 6);
  }
  const HTML = `<div class="sct-head"><b class="sct-back"></b><span class="sct-since"></span></div>
<div class="sct-plot" aria-hidden="true"><canvas class="sct-l"></canvas><small class="sct-top"></small><small class="sct-bot"></small></div>
<div class="sct-foot" aria-hidden="true"><small class="sct-x0"></small><small class="sct-ends"></small><small class="sct-x1"></small></div>`;
  // Same nodes for the whole session: nothing is rebuilt, so nothing blinks.
  function mount(host, opt = {}) {
    host.classList.add('sct'); host.innerHTML = HTML;
    const N = Object.fromEntries(['since', 'back', 'ends', 'l', 'top', 'bot', 'x0', 'x1'].map(q => [q, host.querySelector('.sct-' + q)]));
    const text = (e, s) => { if (e._t !== s) { e._t = s; e.textContent = s; } }, cls = (e, s) => { if (e._c !== s) { e._c = s; e.className = s; } };
    const cv = N.l, pen = cv.getContext('2d'); let wide = 0, high = 0, kept = null, sec = null;
    const line = () => { if (wide && kept) plot(pen, wide, high, kept.v, reach(kept.v), kept.final); };
    // The size comes from the browser when it changes; asking for it at every paint would force a layout.
    const size = (w, h) => { const r = root.devicePixelRatio || 1; if (!(w > 0 && h > 0)) return; wide = w; high = h; cv.width = Math.round(w * r); cv.height = Math.round(h * r); pen.setTransform(r, 0, 0, r, 0, 0); line(); };
    (opt.watch || (f => { const o = new root.ResizeObserver(q => f(q[0].contentRect.width, q[0].contentRect.height)); o.observe(cv); }))(size);
    function draw(v, final) {
      const w = words(v, final);
      text(N.back, w.back); cls(N.back, 'sct-back' + (w.dir > 0 ? ' sct-good' : w.dir < 0 ? ' sct-bad' : ''));      // the one arrow, and the only colour
      text(N.since, w.plain); text(N.ends, w.ends);
      const q = v ? v.key + '/' + Math.floor(v.at) + v.old + !!final + !!v.start : '';      // the line at most once a second
      if (q === sec) return;
      sec = q; kept = v ? { v, final } : null;
      if (host.title !== (w.long || '')) host.title = w.long || '';
      text(N.x0, w.x0); text(N.x1, w.x1);
      const k = v ? reach(v) : 0; text(N.top, v ? '+' + k : ''); text(N.bot, v ? '−' + k : '');
      if (v) line(); else if (wide) pen.clearRect(0, 0, wide, high);
    }
    return { draw };
  }
  root.ApexScoreTrail = Object.freeze({ CFG, create, mount, words });
})(typeof window !== 'undefined' ? window : globalThis);
