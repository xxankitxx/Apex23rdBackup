// K1: gives the page a clock that moves only while the page's own work for that moment is done (timers, frames, sockets, requests).
// Put in before any script of the page. __SID__, __START__ (seconds of the session clock at which the page opens) are filled in by sim.mjs.
(() => {
  const SID = '__SID__', EPOCH = __START__ * 1000, LAT = 20, STEP = 1000 / 30;
  const real = { now: performance.now.bind(performance), raf: window.requestAnimationFrame.bind(window), st: window.setTimeout.bind(window), fetch: window.fetch.bind(window), Date: window.Date };
  let vt = 0, seq = 1, pending = 0, rafs = new Map(); const T = new Map(), socks = new Set(), Q = []; let have = 0, steps = 0; const spent = { wait: 0, cb: 0, frames: 0, settle: 0, draw: 0, nCb: 0, slow: [] }, rn = () => real.now();
  Object.defineProperty(performance, 'now', { value: () => vt, configurable: true });
  window.Date = class Date extends real.Date { constructor(...a) { a.length ? super(...a) : super(EPOCH + vt); } static now() { return Math.floor(EPOCH + vt); } };
  const add = (fn, ms, every, args = []) => { const id = seq++; ms = Math.max(1, +ms || 0); T.set(id, { id, at: vt + ms, fn, every: every ? ms : 0, args, n: id }); return id; };
  window.setTimeout = (fn, ms, ...a) => add(fn, ms, false, a); window.setInterval = (fn, ms, ...a) => add(fn, ms, true, a); window.clearTimeout = window.clearInterval = id => { T.delete(id); };
  window.requestAnimationFrame = cb => { const id = seq++; rafs.set(id, cb); return id; }; window.cancelAnimationFrame = id => { rafs.delete(id); };
  const err = e => real.st(() => { throw e; });
  window.WebSocket = class { constructor(url) { this.url = url; this.readyState = 0; this.kind = /ws\/(state|ticks)/.exec(url)?.[1]; socks.add(this); add(() => { if (this.readyState === 0) { this.readyState = 1; this.onopen?.({}); } }, 5); } send() {} close() { this.readyState = 3; socks.delete(this); add(() => this.onclose?.({}), 1); } };
  window.fetch = (url, o = {}) => new Promise((ok, no) => {
    const u = new URL(url, location.href), sig = o.signal, t = (EPOCH + vt) / 1000; if (sig?.aborted) return no(sig.reason); let over = false; sig?.addEventListener('abort', () => { if (!over) { over = true; no(sig.reason ?? new DOMException('Aborted', 'AbortError')); } });
    const side = /^\/(static\/live|api)\//.test(u.pathname), bin = /\.(mp3|wav)$/.test(u.pathname); pending++;
    real.fetch(side ? `/k1/req?sid=${SID}&t=${t.toFixed(3)}&p=${encodeURIComponent(u.pathname)}` : u.pathname).then(async r => { const buf = bin ? await r.arrayBuffer() : null, text = bin ? '' : await r.text();
      add(() => { if (over) return; over = true; ok({ ok: r.ok, status: r.status, headers: r.headers, url: u.href, text: async () => text, json: async () => JSON.parse(text), arrayBuffer: async () => buf, blob: async () => new Blob([buf || text]) }); }, LAT); }, e => add(() => { if (!over) { over = true; no(e); } }, LAT)).finally(() => { pending--; });
  });
  const ch = new MessageChannel(); let wake = null; ch.port1.onmessage = () => { const w = wake; wake = null; w?.(); }; const turn = () => new Promise(r => { wake = r; ch.port2.postMessage(0); });
  const drain = async () => { for (let i = 0; i < 60; i++) await 0; };
  const settle = async () => { await drain(); if (pending > 0) { while (pending > 0) await new Promise(r => real.st(r, 0)); await drain(); } };
  let ahead = null; const ask = to => real.fetch(`/k1/next?sid=${SID}&to=${((EPOCH + to) / 1000).toFixed(3)}`).then(r => r.text());
  async function need(ms) { while (have < ms) { const to = have + 1000, txt = await (ahead ?? ask(to)); ahead = null; if (txt) for (const l of txt.split('\n')) { const i = l.indexOf('\t'), j = l.indexOf('\t', i + 1); Q.push([+l.slice(0, i) * 1000 - EPOCH, l.slice(i + 1, j), l.slice(j + 1)]); } have = to; ahead = ask(to + 1000); } }
  async function run(sec) {                                       // to this second of the session clock
    const until = sec * 1000 - EPOCH;
    while (vt < until - .01) {
      const end = Math.min(vt + STEP, until); let c0 = rn(); await need(end); spent.wait += rn() - c0;
      for (;;) {
        c0 = rn(); let b = null; for (const x of T.values()) if (x.at <= end && (!b || x.at < b.at || x.at === b.at && x.n < b.n)) b = x;
        const m = Q[0];
        if (m && m[0] <= end && (!b || m[0] <= b.at)) { Q.shift(); vt = Math.max(vt, m[0]); if (V.drop && V.drop(m)) continue; for (const s of [...socks]) if (s.kind === m[1] && s.readyState === 1) { try { s.onmessage?.({ data: m[2] }); } catch (e) { err(e); } } }
        else if (b) { vt = Math.max(vt, b.at); if (b.every) { b.at += b.every; if (b.at < vt) b.at = vt + b.every; b.n = seq++; } else T.delete(b.id); try { typeof b.fn === 'function' ? b.fn(...b.args) : (0, eval)(b.fn); } catch (e) { err(e); } }
        else break;
        spent.cb += rn() - c0; spent.nCb++; c0 = rn(); await settle(); spent.settle += rn() - c0;
      }
      await turn(); vt = end; c0 = rn(); const list = [...rafs.values()]; rafs = new Map(); for (const cb of list) { try { cb(vt); } catch (e) { err(e); } } spent.frames += rn() - c0; c0 = rn(); if (list.length) await settle(); spent.settle += rn() - c0; c0 = rn();
      if (++steps % 30 === 0 || steps < 60) await new Promise(r => real.raf(() => r())); spent.draw += rn() - c0;      // let the browser really draw now and then
    }
    return (EPOCH + vt) / 1000;
  }
  const V = window.__vt = { run, real, get now() { return (EPOCH + vt) / 1000; }, paint: () => new Promise(r => real.raf(() => real.raf(() => real.st(r, 0)))), T, drop: null, spent };
})();
