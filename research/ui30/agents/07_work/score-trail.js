// Moving total of a held trade: keeps its history from the purchase to now, and draws it. DISPLAY ONLY. It never computes a
// score: push() is given the page's own total (insight-model.js callTotal) with the engine's publication time.
// The number drawn is always the last total given, rounded. Nothing is averaged, eased or filled in.
(function (root) {
  'use strict';
  const CFG = Object.freeze({
    cap: 400,        // buckets kept for the whole trade; when full, the bucket doubles in width (1 s, 2 s, 4 s ...)
    back: 60,        // the arrow compares with the total this many seconds ago
    slack: 6,        // ... and accepts a reading at most this much older than that
    still: 3,        // a change of less than this many points is "steady" (half of all seconds move the total by a point)
    gap: 5,          // no reading for longer than this breaks the line
    flash: 5,        // a step of at least this many points between two readings lights the number once
    save: 5,         // seconds between two saves
    late: 10,        // first reading later than this after the purchase: "since the purchase" may not be claimed
    old: 2,          // a total older than this shows its age
    store: 'apex.scoreTrail.v1', bytes: 60000
  });
  const num = x => typeof x === 'number' && Number.isFinite(x);
  const good = t => num(t) && t >= -100 && t <= 100;
  const count = n => Number.isSafeInteger(n) && n >= 0 && n <= 20;

  function create(opt = {}) {
    const store = opt.store === undefined ? safeStore() : opt.store, clock = opt.clock || (() => root.performance.now() / 1000);
    let t = null, seen = null, saved = -Infinity;
    const fresh = (key, tin) => ({ key, tin, w: 1, b: [], r: [], first: null, last: null, hi: null, lo: null, step: 0, from: null });
    // A bucket is [second since the purchase, first, lowest, highest, last, second of its last reading].
    function bucket(at, v) {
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
    // One real reading. key: contract + fill + version of the call. at: the engine's publication time. False = not taken.
    function push(p) {
      if (!p || typeof p.key !== 'string' || !num(p.tin) || !num(p.at) || !good(p.total) || !count(p.n) || !count(p.of) || p.at < p.tin) return false;
      if (!t || t.key !== p.key) { t = restore(p.key, p.tin, p.at) || fresh(p.key, p.tin); seen = null; saved = -Infinity; }
      if (t.last && p.at < t.last.at) return false;          // an older publication never moves the number back
      const again = t.last && p.at === t.last.at, was = t.last;
      const now = { at: p.at, v: p.total, n: p.n, of: p.of };
      t.step = again ? t.step : was && p.at - was.at <= CFG.gap ? Math.round(p.total) - Math.round(was.v) : 0;
      if (!t.first) t.first = now;
      t.last = now; seen = clock();
      if (again) t.r[t.r.length - 1] = [p.at, p.total]; else t.r.push([p.at, p.total]);
      while (t.r.length && t.r[0][0] < p.at - CFG.back - CFG.slack) t.r.shift();
      if (!t.hi || p.total > t.hi.v) t.hi = now;
      if (!t.lo || p.total < t.lo.v) t.lo = now;
      bucket(p.at, p.total);
      if (seen - saved >= CFG.save) save();
      return true;
    }
    // The observer's reading at the fill, for a page opened during the trade. It dates the start; it is not joined to the line.
    function seed(p) {
      if (!t || !p || p.key !== t.key || !good(p.total) || !num(p.at) || p.at < t.tin || p.at - t.tin > CFG.late || !count(p.n) || !count(p.of)) return false;
      if (t.first && t.first.at <= p.at) return false;
      const f = { at: p.at, v: p.total, n: p.n, of: p.of }, s = p.at - t.tin;
      t.first = f; if (p.total > t.hi.v) t.hi = f; if (p.total < t.lo.v) t.lo = f;
      t.b.unshift([Math.floor(s / t.w) * t.w, f.v, f.v, f.v, f.v, s]); if (t.b[1] && t.b[1][0] === t.b[0][0]) t.b.splice(0, 1);
      return true;
    }
    function save() {
      if (!t || !store) return false;
      saved = clock();
      const q = v => Math.round(v * 10) / 10, m = x => x && [x.at, x.v, x.n, x.of];
      try {
        const s = JSON.stringify({ v: 1, key: t.key, tin: t.tin, w: t.w, f: m(t.first), l: m(t.last), h: m(t.hi), o: m(t.lo), b: t.b.map(e => [e[0], q(e[1]), q(e[2]), q(e[3]), q(e[4]), q(e[5])]), r: t.r.map(e => [e[0], q(e[1])]) });
        if (s.length > CFG.bytes) return false;
        store.setItem(CFG.store, s); return true;
      } catch { return false; }                              // private window or full storage: memory only
    }
    function restore(key, tin, at) {
      try {
        const j = JSON.parse(store.getItem(CFG.store) || 'null'), m = a => Array.isArray(a) && a.length === 4 && num(a[0]) && a[0] >= tin && a[0] <= at && good(a[1]) && count(a[2]) && count(a[3]) ? { at: a[0], v: a[1], n: a[2], of: a[3] } : null;
        if (!j || j.v !== 1 || j.key !== key || j.tin !== tin || !Number.isSafeInteger(Math.log2(j.w)) || !Array.isArray(j.b) || !Array.isArray(j.r) || !j.b.length || j.b.length > CFG.cap || j.r.length > 400) return null;
        const f = m(j.f), l = m(j.l), h = m(j.h), o = m(j.o);
        if (!f || !l || !h || !o || f.at > l.at) return null;
        let p = -1;
        for (const e of j.b) { if (!Array.isArray(e) || e.length !== 6 || !num(e[0]) || !num(e[5]) || e[0] <= p || e[5] < e[0] || tin + e[5] > at + 1 || !e.slice(1, 5).every(good)) return null; p = e[0]; }
        if (!j.r.every(e => Array.isArray(e) && num(e[0]) && good(e[1]) && e[0] <= at)) return null;
        return { ...fresh(key, tin), w: j.w, b: j.b, r: j.r, first: f, last: l, hi: h, lo: o };
      } catch { return null; }
    }
    // Everything the drawing needs, from kept readings only. A missing comparison is null, never a guess.
    function view(key) {
      if (!t || !t.last || key !== undefined && key !== t.key) return null;
      const L = t.last, R = Math.round, age = seen == null ? null : Math.max(0, clock() - seen);
      let then = null; for (const e of t.r) if (e[0] <= L.at - CFG.back) then = e; else break;
      if (then && L.at - then[0] > CFG.back + CFG.slack) then = null;
      const atStart = t.first.at - t.tin <= CFG.late;
      return { key: t.key, total: R(L.v), n: L.n, of: L.of, at: L.at, age, old: age == null || age > CFG.old, step: t.step,
        back: then ? R(L.v) - R(then[1]) : null, held: L.at - t.tin,
        start: { v: R(t.first.v), n: t.first.n, at: t.first.at, atStart, change: R(L.v) - R(t.first.v) },
        hi: { v: R(t.hi.v), at: t.hi.at }, lo: { v: R(t.lo.v), at: t.lo.at }, w: t.w, b: t.b, tin: t.tin };
    }
    return { push, seed, save, view, clear() { t = null; seen = null; } };
  }
  function safeStore() { try { return root.localStorage; } catch { return null; } }

  // ---- drawing -------------------------------------------------------------------------------------------------------
  const PAD = 7, INK = { good: '#3ddc97', mid: '#ffc24b', bad: '#ff6b5e', old: '#82a0b0', ink: '#e2edf3', deep: '#0a1721' };
  const sg = v => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v), colour = v => v >= 20 ? 'good' : v <= -20 ? 'bad' : 'mid';
  const two = n => (n < 10 ? '0' : '') + n, hhmm = at => { const s = Math.floor(at + 19800) % 86400; return two(Math.floor(s / 3600)) + ':' + two(Math.floor(s / 60) % 60) + ':' + two(s % 60); };   // Indian time on any laptop
  const ago = s => s < 90 ? Math.round(s) + ' s' : Math.round(s / 60) + ' min';
  // Same distance above and below zero, in whole steps, so a small move never looks big and the zero line never moves alone.
  const reach = v => { const m = Math.max(Math.abs(v.hi.v), Math.abs(v.lo.v)); return m > 80 ? 100 : m > 60 ? 80 : m > 40 ? 60 : 40; };
  // A canvas: no page layout is touched, so a line of 400 pieces costs the page one bitmap.
  function plot(g, wide, high, v, k) {
    const span = Math.max(120, v.held), x = s => PAD + s / span * (wide - 2 * PAD), y = z => PAD + (k - z) * (high - 2 * PAD) / (2 * k), hole = Math.max(CFG.gap, 2 * v.w);
    g.clearRect(0, 0, wide, high);
    g.globalAlpha = .1; g.fillStyle = INK.good; g.fillRect(PAD, y(k), wide - 2 * PAD, y(20) - y(k)); g.fillStyle = INK.bad; g.fillRect(PAD, y(-20), wide - 2 * PAD, y(-k) - y(-20)); g.globalAlpha = 1;
    g.strokeStyle = INK.old; g.lineWidth = 1; g.setLineDash([3, 4]); g.beginPath(); g.moveTo(PAD, y(0)); g.lineTo(wide - PAD, y(0)); g.stroke(); g.setLineDash([]);
    const c = v.old ? INK.old : INK[colour(v.total)]; g.strokeStyle = c; g.lineWidth = 2; g.lineJoin = 'round'; g.beginPath();
    let prev = null;
    for (const e of v.b) {
      const m = x((e[0] + e[5]) / 2);
      if (prev == null || e[0] - prev > hole) g.moveTo(x(e[0]), y(e[1])); else g.lineTo(x(e[0]), y(e[1]));
      if (e[2] < e[1] && e[2] < e[4]) g.lineTo(m, y(e[2])); if (e[3] > e[1] && e[3] > e[4]) g.lineTo(m, y(e[3]));
      g.lineTo(x(e[5]), y(e[4])); prev = e[5];
    }
    g.stroke();
    const dot = (s, z, fill, edge, r) => { g.beginPath(); g.arc(x(s), y(z), r, 0, 7); g.fillStyle = fill; g.fill(); g.strokeStyle = edge; g.lineWidth = 3; g.stroke(); };
    dot(v.start.at - v.tin, v.start.v, INK.deep, INK.ink, 4.5); dot(v.held, v.total, c, INK.deep, 6);
  }
  const HTML = `<div class="sct-now"><b class="sct-n"></b><span class="sct-tag"></span></div>
<div class="sct-moves"><span class="sct-back"></span><span class="sct-since"></span><span class="sct-ends"></span></div>
<div class="sct-plot"><canvas class="sct-l" aria-hidden="true"></canvas><small class="sct-top"></small><small class="sct-bot"></small><small class="sct-x0"></small><small class="sct-x1"></small></div>`;
  function mount(host, opt = {}) {
    host.classList.add('sct'); host.innerHTML = HTML;
    const g = q => host.querySelector('.sct-' + q), N = Object.fromEntries(['n', 'tag', 'back', 'since', 'ends', 'l', 'top', 'bot', 'x0', 'x1'].map(q => [q, g(q)]));
    const calm = opt.calm || (() => root.matchMedia('(prefers-reduced-motion: reduce)').matches), hidden = opt.hidden || (() => root.document.hidden);
    const text = (e, s) => { if (e._t !== s) { e._t = s; e.textContent = s; } }, cls = (e, s) => { if (e._c !== s) { e._c = s; e.className = s; } };
    const cv = N.l, g2 = cv.getContext('2d'); let wide = 0, high = 0, kept = null;
    // The size comes from the browser when it changes; asking for it at every paint would force a layout.
    const size = (w, h) => { const r = root.devicePixelRatio || 1; if (!(w > 0 && h > 0)) return; wide = w; high = h; cv.width = Math.round(w * r); cv.height = Math.round(h * r); g2.setTransform(r, 0, 0, r, 0, 0); if (kept) plot(g2, wide, high, kept, reach(kept)); };
    (opt.watch || (f => { const o = new root.ResizeObserver(q => f(q[0].contentRect.width, q[0].contentRect.height)); o.observe(cv); }))(size);
    let sec = null, flashAt = null, turn = 0, away = false, was = null, fl = '';
    // Same nodes for the whole session: no rebuild, so nothing blinks and a flash can finish.
    function draw(v) {
      if (hidden()) { away = true; return false; }           // the history still grows in push(); one paint on return
      host.hidden = !v; if (!v) { sec = null; was = null; return false; }
      const c = colour(v.total), returned = away; away = false;
      if (was !== v.key) { was = v.key; sec = null; flashAt = v.at; fl = ''; }
      if (returned) flashAt = v.at;
      else if (!v.old && v.at !== flashAt) { flashAt = v.at; if (Math.abs(v.step) >= CFG.flash && !calm()) { turn ^= 1; fl = ' sct-f' + turn + (v.step > 0 ? ' sct-up' : ' sct-dn'); } }
      cls(N.n, 'sct-n sct-' + c + fl); text(N.n, sg(v.total) || '0');
      host.classList.toggle('sct-old', v.old);
      text(N.tag, v.old ? (v.age == null ? 'last known, at ' + hhmm(v.at) : 'last known, ' + ago(v.age) + ' ago') : 'total now · ' + v.n + ' of ' + v.of + ' readings');
      const b = v.old ? null : v.back, dir = b == null ? '' : Math.abs(b) < CFG.still ? '●' : b > 0 ? '▲' : '▼';
      cls(N.back, 'sct-back' + (dir === '▲' ? ' sct-good' : dir === '▼' ? ' sct-bad' : ''));
      text(N.back, v.old ? 'waiting for a new reading' : b == null ? (v.held < CFG.back ? 'arrow after the first minute' : 'no reading a minute ago') : dir === '●' ? '● steady over the last minute' : `${dir} ${Math.abs(b)} ${b > 0 ? 'up' : 'down'} in the last minute`);
      const s = v.start;
      text(N.since, (s.atStart ? 'since the purchase ' : 'since ' + hhmm(s.at).slice(0, 5) + ' (page opened late) ') + (sg(s.change) || '0') + ' · it was ' + sg(s.v) + (s.n !== v.n ? ' on ' + s.n + ' readings' : ''));
      text(N.ends, `highest ${sg(v.hi.v)} at ${hhmm(v.hi.at).slice(0, 5)} · lowest ${sg(v.lo.v)} at ${hhmm(v.lo.at).slice(0, 5)}`);
      const q = v.key + '/' + Math.floor(v.at) + v.old;             // the line at most once a second; the number on every reading
      if (q !== sec) {
        sec = q; kept = v; const k = reach(v); if (wide) plot(g2, wide, high, v, k);
        text(N.top, '+' + k); text(N.bot, '−' + k); text(N.x0, (s.atStart ? 'bought ' : 'first seen ') + hhmm(s.atStart ? v.tin : s.at).slice(0, 5)); text(N.x1, v.held > 240 ? 'now ' + hhmm(v.at).slice(0, 5) : '');
      }
      return true;
    }
    return { draw };
  }
  root.ApexScoreTrail = { CFG, create, mount };
})(typeof window !== 'undefined' ? window : globalThis);
