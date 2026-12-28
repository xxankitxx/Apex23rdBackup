// K4: runs inside the page. window.__k4.collect(ROWS) -> every panel row measured, every visible text measured.
// ROWS = [{no, sel, has?}]   sel = CSS, has = text the element must contain
window.__k4 = (() => {
  const parseColor = s => {
    if (!s) return null; let m = s.match(/^rgba?\(([^)]+)\)/);
    if (m) { const p = m[1].split(/[\s,\/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; }
    m = s.match(/^color\(srgb\s+([\d.e-]+)\s+([\d.e-]+)\s+([\d.e-]+)(?:\s*\/\s*([\d.e-]+))?\)/);
    if (m) return [m[1] * 255, m[2] * 255, m[3] * 255, m[4] === undefined ? 1 : +m[4]];
    return null;
  };
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const over = (t, b) => { const a = t[3]; return [t[0] * a + b[0] * (1 - a), t[1] * a + b[1] * (1 - a), t[2] * a + b[2] * (1 - a), 1]; };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const colRe = /rgba?\([^)]+\)|color\(srgb[^)]+\)/g;
  const styleCache = new WeakMap(), cs = e => { let s = styleCache.get(e); if (!s) styleCache.set(e, s = getComputedStyle(e)); return s; };
  // candidate backgrounds behind an element's text (several when a gradient is in the way)
  const bgCands = el => {
    const chain = []; for (let x = el; x; x = x.parentElement) chain.push(x);
    let start = chain.length - 1, base = [[255, 255, 255, 1]];
    for (let i = 0; i < chain.length; i++) { const c = parseColor(cs(chain[i]).backgroundColor); if (c && c[3] >= 1) { start = i; break; } }
    let cands = base, grad = false;
    for (let i = start; i >= 0; i--) {
      const s = cs(chain[i]), c = parseColor(s.backgroundColor);
      if (c && c[3] > 0) cands = cands.map(b => over(c, b));
      if (s.backgroundImage && s.backgroundImage !== 'none' && /gradient/.test(s.backgroundImage)) {
        const cols = (s.backgroundImage.match(colRe) || []).map(parseColor).filter(Boolean);
        if (cols.length) { grad = true; let nx = []; for (const b of cands) for (const g of cols) nx.push(over(g, b)); nx.sort((a, b) => lum(a) - lum(b)); cands = nx.length > 2 ? [nx[0], nx[nx.length - 1]] : nx; }
      }
    }
    return { cands, grad };
  };
  const opac = el => { let o = 1; for (let x = el; x; x = x.parentElement) o *= +cs(x).opacity; return o; };
  const greyOf = el => { let o = 1, g = 0; for (let x = el; x && x !== document.documentElement; x = x.parentElement) { const s = cs(x); o *= +s.opacity; const m = /(grayscale|saturate|brightness)\(([\d.]+)(%?)\)/.exec(s.filter); if (m) { const v = m[2] / (m[3] ? 100 : 1); if (m[1] === 'grayscale') g = Math.max(g, v); else if (v < 1) g = Math.max(g, 1 - v); } } return o < .75 ? 'faded ' + o.toFixed(2) : g > .2 ? 'greyed ' + g.toFixed(2) : ''; };
  const path = el => { const bits = []; for (let x = el, n = 0; x && x !== document.body && n < 4; x = x.parentElement, n++) { if (x.id) { bits.unshift('#' + x.id); break; } const c = [...x.classList].slice(0, 2).join('.'); bits.unshift(x.tagName.toLowerCase() + (c ? '.' + c : '')); } return bits.join(' > '); };
  const blockOf = el => { for (let x = el; x; x = x.parentElement) { const d = cs(x).display; if (!/^inline/.test(d) && d !== 'contents') return x; } return el; };
  const detailsChain = el => { const ch = []; for (let x = el.parentElement; x; x = x.parentElement) if (x.tagName === 'DETAILS') { const insideSummary = el.closest('summary') && el.closest('summary').parentElement === x; if (!insideSummary) ch.unshift({ id: x.id || '', label: (x.querySelector(':scope > summary')?.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40), open: x.open }); } return ch; };
  const region = el => { if (el.closest('header.bar')) return el.closest('#strip') ? 'strip' : 'header'; const s = el.closest('main > section, #folds > details'); return s ? (s.id || s.className) : 'other'; };

  function texts() {
    const vw = innerWidth, vh = innerHeight, sx = scrollX, sy = scrollY, out = [];
    const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), range = document.createRange();
    for (let n = tw.nextNode(); n; n = tw.nextNode()) {
      const raw = n.nodeValue; if (!raw || !raw.trim()) continue; const p = n.parentElement; if (!p) continue;
      const tag = p.tagName; if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'NOSCRIPT' || tag === 'TITLE') continue;
      if (tag === 'OPTION') { const sel = p.closest('select'); if (!sel || sel.selectedOptions[0] !== p || !sel.checkVisibility({ visibilityProperty: true }) || !sel.getClientRects().length) continue; const r = sel.getBoundingClientRect(); const s = cs(sel); out.push(mk(n, sel, [r], s, raw)); continue; }
      if (!p.checkVisibility({ visibilityProperty: true })) continue;
      range.selectNodeContents(n); const rects = [...range.getClientRects()].filter(r => r.width > .5 && r.height > .5); if (!rects.length) continue;
      const s = cs(p); if (s.visibility === 'hidden' || s.visibility === 'collapse') continue;
      const o = mk(n, p, rects, s, raw); if (o) out.push(o);
    }
    function mk(n, p, rects, s, raw) {
      const op = opac(p); if (op < .02) return null;
      // clipping ancestors
      let cut = '', vis = rects.map(r => ({ l: r.left, t: r.top, r: r.right, b: r.bottom }));
      const full = vis.reduce((a, r) => a + (r.r - r.l) * (r.b - r.t), 0);
      for (let x = p; x && x !== document.documentElement; x = x.parentElement) {
        const xs = cs(x), ox = xs.overflowX, oy = xs.overflowY; if (ox === 'visible' && oy === 'visible') continue;
        const b = x.getBoundingClientRect(); const scrollable = /auto|scroll/.test(ox + oy);
        for (const r of vis) {
          const over = (ox !== 'visible' && (r.r > b.right + 1.5 || r.l < b.left - 1.5)) || (oy !== 'visible' && (r.b > b.bottom + 1.5 || r.t < b.top - 1.5));
          if (over && !cut) cut = (scrollable ? 'scrollbox ' : 'cut ') + path(x) + ' ' + ox + '/' + oy;
          if (ox !== 'visible') { r.l = Math.max(r.l, b.left); r.r = Math.min(r.r, b.right); } if (oy !== 'visible') { r.t = Math.max(r.t, b.top); r.b = Math.min(r.b, b.bottom); }
        }
      }
      const left = vis.reduce((a, r) => a + Math.max(0, r.r - r.l) * Math.max(0, r.b - r.t), 0);
      if (left < .1 * full && left < 12) return null;                       // clipped away on purpose (screen-reader text)
      if (s.textOverflow === 'ellipsis' && p.scrollWidth > p.clientWidth + 1) cut = cut || ('ellipsis ' + path(p));
      const col = parseColor(s.color) || [0, 0, 0, 1], bg = bgCands(p);
      let cr = 99; for (const b of bg.cands) { const t = over([col[0], col[1], col[2], col[3] * op], b); cr = Math.min(cr, ratio(t, b)); }
      const top = Math.min(...rects.map(r => r.top)) + sy, lft = Math.min(...rects.map(r => r.left)) + sx, rgt = Math.max(...rects.map(r => r.right)) + sx, bot = Math.max(...rects.map(r => r.bottom)) + sy;
      const dc = detailsChain(p);
      return { el: p, node: n, text: raw.replace(/\s+/g, ' ').trim(), px: parseFloat(s.fontSize), w: +s.fontWeight || 400, cr: +cr.toFixed(2), grad: bg.grad, cut, off: rgt > vw + sx + 1.5 || lft < -1.5, top: Math.round(top), left: Math.round(lft), right: Math.round(rgt), bottom: Math.round(bot), lines: rects.map(r => [r.left + sx, r.top + sy, r.right + sx, r.bottom + sy]), depth: dc.length, fold: dc[0]?.id || '', inner: dc.slice(1).map(d => d.id || d.label).join(' > '), region: region(p), path: path(p), color: s.color };
    }
    return out;
  }
  const count = tx => ({ w: tx.split(/\s+/).filter(x => /[A-Za-z]/.test(x)).length, n: (tx.match(/[\d][\d,.]*/g) || []).length });

  function collect(ROWS) {
    const T = texts(), vh = innerHeight, vw = innerWidth;
    const byEl = new Map(); for (const t of T) { for (let x = t.el; x; x = x.parentElement) { let a = byEl.get(x); if (!a) byEl.set(x, a = []); a.push(t); } }
    const rows = [];
    for (const R of ROWS) {
      let els = []; let err = ''; try { els = [...document.querySelectorAll(R.sel)]; } catch (e) { err = String(e.message).slice(0, 80); }
      if (R.has) els = els.filter(e => (e.textContent || '').toLowerCase().includes(R.has.toLowerCase()));
      const o = { no: R.no, sel: R.sel, n: els.length, err };
      const shown = els.filter(e => { if (!e.checkVisibility({ visibilityProperty: true })) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; });
      o.shown = shown.length;
      if (els.length) {
        const e0 = shown[0] || els[0]; o.region = region(e0); o.details = detailsChain(e0).map(d => (d.id || d.label) + (d.open ? '' : ' (closed)'));
        o.hiddenAttr = els.some(e => e.hidden || e.closest('[hidden]')); o.display = cs(e0).display;
        o.all = (els.map(e => e.textContent || '').join(' | ')).replace(/\s+/g, ' ').trim().slice(0, 260);
        o.titles = els.flatMap(e => [e, ...e.querySelectorAll('[title]')]).filter(x => x.title).length;
        o.pstate = (e0.closest('[data-pstate]') || e0.querySelector('[data-pstate]'))?.getAttribute('data-pstate') || '';
      }
      if (shown.length) {
        let l = 1e9, t = 1e9, r = -1e9, b = -1e9; for (const e of shown) { const q = e.getBoundingClientRect(); l = Math.min(l, q.left); t = Math.min(t, q.top + scrollY); r = Math.max(r, q.right); b = Math.max(b, q.bottom + scrollY); }
        o.rect = [Math.round(l), Math.round(t), Math.round(r - l), Math.round(b - t)];
        const seen = new Set(), ts = []; for (const e of shown) for (const x of (byEl.get(e) || [])) if (!seen.has(x)) { seen.add(x); ts.push(x); }
        ts.sort((a, b) => a.top - b.top || a.left - b.left);
        o.vis = ts.map(x => x.text).join(' ¦ ').slice(0, 700); o.nodes = ts.length; const c = count(ts.map(x => x.text).join(' ')); o.words = c.w; o.nums = c.n;
        if (ts.length) {
          const mn = ts.reduce((a, x) => x.px < a.px ? x : a); o.minPx = mn.px; o.minPxText = mn.text.slice(0, 40);
          const mc = ts.reduce((a, x) => x.cr < a.cr ? x : a); o.minCr = mc.cr; o.minCrText = mc.text.slice(0, 40) + (mc.grad ? ' [grad]' : '');
          o.cut = ts.filter(x => x.cut).slice(0, 4).map(x => x.text.slice(0, 40) + ' <' + x.cut + '>'); o.off = ts.filter(x => x.off).slice(0, 3).map(x => x.text.slice(0, 40));
          o.small = ts.filter(x => x.px < 11.95).length; o.lowc = ts.filter(x => x.cr < 4.5).length;
        }
        o.grey = greyOf(shown[0]); o.canvas = shown.reduce((a, e) => a + e.querySelectorAll('canvas,svg').length + (/^(CANVAS|svg)$/i.test(e.tagName) ? 1 : 0), 0);
      }
      rows.push(o);
    }
    // blocks: text per block element, for the length of sentences
    const blocks = new Map(); for (const t of T) { const b = blockOf(t.el); let a = blocks.get(b); if (!a) blocks.set(b, a = { ts: [] }); a.ts.push(t); }
    const long = []; for (const [b, a] of blocks) { const tx = a.ts.map(x => x.text).join(' ').replace(/\s+/g, ' ').trim(); const sents = tx.split(/(?<=[.!?])\s+(?=[A-Z0-9"'(])/); let worst = 0, ws = ''; for (const s of sents) { const n = s.split(/\s+/).filter(x => /[A-Za-z0-9]/.test(x)).length; if (n > worst) { worst = n; ws = s; } } const all = tx.split(/\s+/).filter(x => /[A-Za-z0-9]/.test(x)).length; if (worst > 16 || all > 24) long.push({ worst, all, text: (worst > 16 ? ws : tx).slice(0, 230), path: path(b), depth: a.ts[0].depth, fold: a.ts[0].fold, inner: a.ts[0].inner, region: a.ts[0].region, top: a.ts[0].top, summary: !!b.closest('summary') }); }
    // overlaps between two different texts
    const L = []; for (const t of T) for (const q of t.lines) L.push({ t, l: q[0], T: q[1], r: q[2], b: q[3] }); L.sort((a, b) => a.T - b.T);
    const overlaps = []; for (let i = 0; i < L.length && overlaps.length < 80; i++) { const a = L[i]; for (let j = i + 1; j < L.length && L[j].T < a.b - 2; j++) { const b = L[j]; if (a.t === b.t || a.t.el === b.t.el) continue; if (a.t.el.contains(b.t.el) || b.t.el.contains(a.t.el)) continue; const w = Math.min(a.r, b.r) - Math.max(a.l, b.l), h = Math.min(a.b, b.b) - Math.max(a.T, b.T); if (w > 3 && h > 3) overlaps.push({ a: a.t.text.slice(0, 40), b: b.t.text.slice(0, 40), pa: a.t.path, pb: b.t.path, w: Math.round(w), h: Math.round(h), top: Math.round(a.T), left: Math.round(Math.max(a.l, b.l)) }); } }
    const slim = t => ({ text: t.text.slice(0, 70), px: t.px, cr: t.cr, grad: t.grad, cut: t.cut, top: t.top, left: t.left, path: t.path, region: t.region, fold: t.fold, inner: t.inner, color: t.color, w: t.w });
    const first = T.filter(t => t.top < vh), allTx = T.map(t => t.text).join(' ');
    const reg = {}; for (const t of T) { const k = t.fold ? 'fold:' + t.fold : t.region; const c = count(t.text); (reg[k] = reg[k] || { w: 0, n: 0, firstW: 0, firstN: 0 }); reg[k].w += c.w; reg[k].n += c.n; if (t.top < vh) { reg[k].firstW += c.w; reg[k].firstN += c.n; } }
    return {
      at: (document.querySelector('#clock')?.textContent || '').trim(), vw, vh, docH: document.documentElement.scrollHeight, docW: document.documentElement.scrollWidth, texts: T.length,
      count: { first: count(first.map(t => t.text).join(' ')), all: count(allTx) }, regions: reg,
      firstText: first.sort((a, b) => a.top - b.top || a.left - b.left).map(t => t.text),
      small: T.filter(t => t.px < 11.95).map(slim), lowc: T.filter(t => t.cr < 4.5).map(slim), cut: T.filter(t => t.cut).map(slim), off: T.filter(t => t.off).map(slim), overlaps, long,
      details: [...document.querySelectorAll('details')].map(d => ({ id: d.id || path(d), open: d.open, label: (d.querySelector(':scope > summary')?.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 50), shown: d.checkVisibility() })),
      rows
    };
  }
  async function openFolds(all) {
    const sleep = ms => new Promise(r => setTimeout(r, ms)); let n = 0;
    for (let pass = 0; pass < (all ? 4 : 1); pass++) {
      const ds = [...document.querySelectorAll(all ? 'details' : '#folds > details.fold')].filter(d => !d.open && (all ? d.checkVisibility() : true));
      if (!ds.length) break; for (const d of ds) { const s = d.querySelector(':scope > summary'); if (s) s.click(); else d.open = true; n++; } await sleep(700);
    }
    return n;
  }
  async function sweep() { const sleep = ms => new Promise(r => setTimeout(r, ms)); const H = document.documentElement.scrollHeight; for (let y = 0; y < H; y += 1400) { scrollTo(0, y); await sleep(90); } scrollTo(0, 0); await sleep(300); return H; }
  // one fold at a time, as the owner opens it
  const folds = () => [...document.querySelectorAll('#folds > details.fold')].map(d => d.id);
  async function foldOpen(id, inner) { const sleep = ms => new Promise(r => setTimeout(r, ms)); const d = document.getElementById(id); if (!d.open) d.querySelector(':scope > summary').click(); await sleep(500);
    let n = 0; if (inner) for (let pass = 0; pass < 4; pass++) { const ds = [...d.querySelectorAll('details')].filter(x => !x.open && x.checkVisibility()); if (!ds.length) break; for (const x of ds) { x.dataset.k4 = '1'; const s = x.querySelector(':scope > summary'); if (s) s.click(); else x.open = true; n++; } await sleep(500); }
    d.scrollIntoView({ block: 'start' }); await sleep(600); const r = d.getBoundingClientRect(); return { n, top: Math.round(r.top + scrollY), h: Math.round(r.height), title: d.querySelector(':scope > summary').innerText.replace(/\s+/g, ' ').trim() }; }
  async function foldClose(id) { const sleep = ms => new Promise(r => setTimeout(r, ms)); const d = document.getElementById(id); for (const x of d.querySelectorAll('details[data-k4]')) { if (x.open) { const s = x.querySelector(':scope > summary'); if (s) s.click(); else x.open = false; } delete x.dataset.k4; } await sleep(200); if (d.open) d.querySelector(':scope > summary').click(); await sleep(300); scrollTo(0, 0); return true; }
  return { collect, openFolds, sweep, texts, folds, foldOpen, foldClose };
})();
'ok'
