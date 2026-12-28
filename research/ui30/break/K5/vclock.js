// K2 (after K1's vclock.js): the page's clock stands still while the page works; sockets, requests, tab visibility and the laptop's clock follow the test.
// __SID__, __START__ = true session second at which this page opens, __OFF__ = what the laptop's clock is off by then, __NET__ = up|down|stall
(() => {
  const SID = '__SID__', T0 = __START__, LAT = 20, STEP = 1000 / 30, REFUSED = __REFUSED__; let off = __OFF__, net = '__NET__', hidden = false, hiddenAt = 0;
  const real = { now: performance.now.bind(performance), raf: window.requestAnimationFrame.bind(window), st: window.setTimeout.bind(window), fetch: window.fetch.bind(window), Date: window.Date };
  let vt = 0, seq = 1, pending = 0, rafs = new Map(); const T = new Map(), socks = new Set(), Q = []; let have = 0, steps = 0; const now = () => T0 + vt / 1000;
  Object.defineProperty(performance, 'now', { value: () => vt, configurable: true });
  window.Date = class Date extends real.Date { constructor(...a) { a.length ? super(...a) : super((now() + off) * 1000); } static now() { return Math.floor((now() + off) * 1000); } };
  Object.defineProperty(document, 'hidden', { get: () => hidden, configurable: true }); Object.defineProperty(document, 'visibilityState', { get: () => hidden ? 'hidden' : 'visible', configurable: true });
  // a hidden tab: Chrome runs its timers at most once a second, and after five minutes chained timers once a minute; no frames
  const due = at => { if (!hidden) return at; const g = vt - hiddenAt > 300000 ? 60000 : 1000; return Math.ceil(at / g) * g; };
  const add = (fn, ms, every, args = []) => { const id = seq++; ms = Math.max(1, +ms || 0); T.set(id, { id, at: vt + ms, fn, every: every ? ms : 0, args, n: id }); return id; };
  window.setTimeout = (fn, ms, ...a) => add(fn, ms, false, a); window.setInterval = (fn, ms, ...a) => add(fn, ms, true, a); window.clearTimeout = window.clearInterval = id => { T.delete(id); };
  window.requestAnimationFrame = cb => { const id = seq++; rafs.set(id, cb); return id; }; window.cancelAnimationFrame = id => { rafs.delete(id); };
  const err = e => real.st(() => { throw e; });
  const inner = (fn, ms) => { const id = seq++; T.set(id, { id, at: vt + ms, fn, every: 0, args: [], n: id, net: 1 }); return id; };          // the network's own steps are never throttled
  window.WebSocket = class { constructor(url) { this.url = url; this.readyState = 0; this.kind = /ws\/(state|ticks)/.exec(url)?.[1]; V.tries.push([+now().toFixed(2), this.kind, net]);
    if (net === 'down') inner(() => { this.readyState = 3; this.onerror?.({}); this.onclose?.({ code: 1006 }); }, REFUSED); else { socks.add(this); if (net === 'stall') this.wait = true; else inner(() => this.up(), 5); } }
    async up() { if (this.readyState !== 0) return; this.readyState = 1; this.wait = false; this.onopen?.({}); if (net !== 'up') return; pending++; try { const r = await real.fetch(`/k5/hello?sid=${SID}&kind=${this.kind}&t=${now().toFixed(3)}`), x = await r.text(); if (x) inner(() => this.get(x), 3); } finally { pending--; } }
    get(x) { if (this.readyState === 1) { try { this.onmessage?.({ data: x }); } catch (e) { err(e); } } }
    send() {} close(code) { if (this.readyState > 1) return; this.readyState = 3; socks.delete(this); inner(() => this.onclose?.({ code: code || 1005 }), 1); } };
  window.fetch = (url, o = {}) => new Promise((ok, no) => {
    const u = new URL(url, location.href), sig = o.signal; if (sig?.aborted) return no(sig.reason); let over = false; sig?.addEventListener('abort', () => { if (!over) { over = true; no(sig.reason ?? new DOMException('Aborted', 'AbortError')); } });
    const side = /^\/(static\/live|api)\//.test(u.pathname), bin = /\.(mp3|wav)$/.test(u.pathname); V.asked[u.pathname] = (V.asked[u.pathname] || 0) + 1;
    const fail = () => inner(() => { if (!over) { over = true; no(new TypeError('Failed to fetch')); } }, REFUSED);
    const ask = () => { if (over) return; if (net === 'down') return fail(); if (net === 'stall') return void inner(ask, 200); pending++;
      real.fetch(side ? `/k5/req?sid=${SID}&t=${now().toFixed(3)}&p=${encodeURIComponent(u.pathname)}` : u.pathname).then(async r => { const kind = r.headers.get('X-K5-Net'), late = +(r.headers.get('X-K5-Late') || 0), buf = bin ? await r.arrayBuffer() : null, text = bin ? '' : await r.text(); if (kind === 'fail') return fail(); if (kind === 'hang') return void inner(ask, 200);
        inner(() => { if (over) return; if (net === 'down') return fail(); over = true; const j = V.spoil?.(u.pathname, text) ?? text; ok({ ok: r.ok, status: r.status, headers: r.headers, url: u.href, text: async () => j, json: async () => JSON.parse(j), arrayBuffer: async () => buf, blob: async () => new Blob([buf || j]) }); }, LAT + late); }, () => fail()).finally(() => { pending--; }); };
    ask();
  });
  const ch = new MessageChannel(); let wake = null; ch.port1.onmessage = () => { const w = wake; wake = null; w?.(); }; const turn = () => new Promise(r => { wake = r; ch.port2.postMessage(0); });
  const drain = async () => { for (let i = 0; i < 60; i++) await 0; };
  const settle = async () => { await drain(); if (pending > 0) { while (pending > 0) await new Promise(r => real.st(r, 0)); await drain(); } };
  async function need(ms) { while (have < ms) { const to = have + 1000, txt = await real.fetch(`/k5/next?sid=${SID}&from=${(T0 + have / 1000).toFixed(3)}&to=${(T0 + to / 1000).toFixed(3)}`).then(r => r.text()); if (txt) for (const l of txt.split('\n')) { const i = l.indexOf('\t'), j = l.indexOf('\t', i + 1); Q.push([(+l.slice(0, i) - T0) * 1000, l.slice(i + 1, j), l.slice(j + 1)]); } have = to; } }
  const control = x => { V.net.push([+now().toFixed(2), x]);
    if (x === 'down') { net = 'down'; for (const s of [...socks]) { socks.delete(s); const was = s.readyState; s.readyState = 3; inner(() => { if (was === 0) s.onerror?.({}); s.onclose?.({ code: 1006 }); }, 1); } }
    else if (x === 'up') net = 'up'; else if (x === 'stall') net = 'stall'; else if (x === 'flow') { net = 'up'; for (const s of socks) if (s.wait) inner(() => s.up(), 5); }
    else if (x.startsWith('clock ')) off += +x.slice(6); };
  async function run(sec) {
    const until = (sec - T0) * 1000;
    while (vt < until - .01) {
      const end = Math.min(vt + STEP, until); await need(end);
      for (;;) {
        let b = null, bt = 0; for (const x of T.values()) { const at = x.net ? x.at : due(x.at); if (at <= end && (!b || at < bt || at === bt && x.n < b.n)) { b = x; bt = at; } }
        const m = Q[0];
        if (m && m[0] <= end && (!b || m[0] <= bt)) { Q.shift(); vt = Math.max(vt, m[0]); if (m[1] === 'net') control(m[2]); else for (const s of [...socks]) if (s.kind === m[1] && s.readyState === 1) s.get(m[2]); }
        else if (b) { vt = Math.max(vt, bt); if (b.every) { b.at = Math.max(b.at + b.every, vt - b.every); if (b.at <= vt) b.at = vt + b.every; b.n = seq++; } else T.delete(b.id); try { typeof b.fn === 'function' ? b.fn(...b.args) : (0, eval)(b.fn); } catch (e) { err(e); } }
        else break;
        await settle();
      }
      await turn(); vt = end; if (!hidden) { const list = [...rafs.values()]; rafs = new Map(); for (const cb of list) { try { cb(vt); } catch (e) { err(e); } } if (list.length) await settle(); }
      if (++steps % 60 === 0 || steps < 30) await new Promise(r => real.raf(() => r()));
    }
    return now();
  }
  const V = window.__vt = { run, real, get now() { return now(); }, get laptop() { return now() + off; }, get netState() { return net; }, get off() { return off; }, asked: {}, tries: [], net: [], spoil: null, T,
    hide(x) { hidden = x; if (x) hiddenAt = vt; document.dispatchEvent(new Event('visibilitychange', { bubbles: true })); window.dispatchEvent(new Event(x ? 'blur' : 'focus')); return hidden; },
    paint: () => new Promise(r => real.raf(() => real.raf(() => real.st(r, 0)))) };
})();
