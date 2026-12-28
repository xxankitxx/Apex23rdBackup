// K5: runs inside the page, reads only (the names test puts names into the page's own elements and puts the old text back).
(() => {
  if (window.__look) return 'already';
  const SKIP = new Set(['SCRIPT', 'STYLE', 'OPTION', 'TITLE', 'NOSCRIPT']);
  const path = e => { const out = []; for (let x = e, i = 0; x && x !== document.body && i < 4; x = x.parentElement, i++) { out.unshift(x.id ? '#' + x.id : x.tagName.toLowerCase() + ([...x.classList].slice(0, 1).map(c => '.' + c).join(''))); if (x.id) break; } return out.join('>'); };
  const clipBox = e => { let L = 0, T = -1e9, R = document.documentElement.clientWidth, B = 1e9; for (let x = e; x && x !== document.documentElement && x !== document.body; x = x.parentElement) { const s = getComputedStyle(x); if (s.display === 'inline') continue; const r = x.getBoundingClientRect(); if (s.overflowX !== 'visible') { L = Math.max(L, r.left); R = Math.min(R, r.right); } if (s.overflowY !== 'visible') { T = Math.max(T, r.top); B = Math.min(B, r.bottom); } } return [L, T, R, B]; };
  window.__pieces = root => {
    const out = [], w = document.createTreeWalker(root || document.body, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) { const s = n.nodeValue.replace(/\s+/g, ' ').trim(); if (!s) continue; const e = n.parentElement; if (!e || SKIP.has(e.tagName) || e.closest('.lc-sr,.sr,.sr-only')) continue;
      if (e.checkVisibility && !e.checkVisibility({contentVisibilityAuto: false, opacityProperty: true, visibilityProperty: true})) continue;
      const r0 = document.createRange(); r0.selectNodeContents(n); const rs = [...r0.getClientRects()].filter(r => r.width > .5 && r.height > .5); if (!rs.length) continue; const c = getComputedStyle(e);
      const b = [Math.min(...rs.map(r => r.left)), Math.min(...rs.map(r => r.top)), Math.max(...rs.map(r => r.right)), Math.max(...rs.map(r => r.bottom))], k = clipBox(e); if (b[2] <= k[0] || b[0] >= k[2] || b[3] <= k[1] || b[1] >= k[3] || k[3] - k[1] < 3) continue;
      const cut = Math.max(k[0] - b[0], b[2] - k[2], 0), cutY = Math.max(k[1] - b[1], b[3] - k[3], 0); out.push({p: path(e), s, b: b.map(x => +x.toFixed(1)), f: parseFloat(c.fontSize), cut: +cut.toFixed(1), cutY: +cutY.toFixed(1), col: c.color, ell: c.textOverflow === 'ellipsis' && e.scrollWidth > e.clientWidth + 1, e}); }
    return out; };
  const words = s => (s.match(/[A-Za-z][A-Za-z']*/g) || []).length, figs = s => (s.match(/[+\-−₹]*\d[\d,.:]*/g) || []).length;
  const overlaps = all => { const over = []; for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) { const a = all[i], c = all[j]; if (a.e === c.e || a.e.contains(c.e) || c.e.contains(a.e)) continue; const x = Math.min(a.b[2], c.b[2]) - Math.max(a.b[0], c.b[0]), ha = a.b[3] - a.b[1], hc = c.b[3] - c.b[1], y = Math.min(a.b[3], c.b[3]) - Math.max(a.b[1], c.b[1]); if (x > 2 && y > .45 * Math.min(ha, hc)) over.push([a.p, a.s.slice(0, 40), c.p, c.s.slice(0, 40), +x.toFixed(0), +y.toFixed(0)]); if (over.length > 40) return over; } return over; };
  const outline = x => [x.p, x.s, Math.round(x.b[0]), Math.round(x.b[1]), x.f];
  window.__look = () => {
    const all = window.__pieces(), H = innerHeight, y0 = 0, first = all.filter(x => x.b[1] < H - 4 && x.b[3] > y0), t = first.map(x => x.s).join(' ');
    return {W: innerWidth, H, page: document.documentElement.scrollHeight, wide: document.documentElement.scrollWidth, words: words(t), figs: figs(t), allWords: words(all.map(x => x.s).join(' ')), allFigs: figs(all.map(x => x.s).join(' ')), first: first.map(outline), rest: all.filter(x => !first.includes(x)).map(outline),
      cut: all.filter(x => x.cut > 1 || x.cutY > 4 || x.ell).map(x => [x.p, x.s.slice(0, 80), x.cut, x.cutY, x.ell]), small: all.filter(x => x.f < 12).map(x => [x.p, x.s.slice(0, 40), x.f]), over: overlaps(all),
      view: (() => { try { const v = ApexInsights.view(); return {total: v.shown, word: v.word, answered: v.answered, tone: v.tone, state: v.state, strike: v.strike, side: v.side, rows: v.rows.map(r => [r.id, r.points, r.state, r.say])}; } catch (e) { return String(e); } })(), trade: (() => { try { const {waits, skipped, ...t} = ApexTrade.view(); return t; } catch (e) { return String(e); } })()};
  };
  window.__openAll = on => { let n = 0; for (const d of document.querySelectorAll('details')) if (d.open !== on) { d.open = on; n++; } return n; };
  window.__codes = () => {                          // codes left in what can be seen, and in the tooltips of what can be seen
    const keys = new Set(Object.keys(ApexBooks.table)), hits = [], tips = []; const extra = /\b(RAW|CE|PE|c20\w*|ts_\w+|exe|nan|NaN|null|undefined|Infinity|true|false|\[object \w+\])\b/;
    const test = s => { const out = []; for (const w of s.match(/[A-Za-z][\w.]*/g) || []) { const c = w.replace(/\.+$/, ''); if (keys.has(c) || /_/.test(c) || extra.test(c)) out.push(c); } return out; };
    for (const x of window.__pieces()) { const h = test(x.s); if (h.length) hits.push([h.join(','), x.p, x.s.slice(0, 110), Math.round(x.b[1] + scrollY)]); }
    const seen = new Set(); for (const e of document.querySelectorAll('[title]')) { if (e.checkVisibility && !e.checkVisibility({visibilityProperty: true})) continue; const h = test(e.title), k = h.join(',') + path(e).replace(/\d/g, ''); if (h.length && !seen.has(k)) { seen.add(k); tips.push([h.join(','), path(e), e.title.slice(0, 110)]); } }
    return {hits, tips: tips.slice(0, 60), nTips: tips.length}; };
  window.__names = (list, where) => {               // every name into the page's own places; what is cut, wrapped, or runs into its neighbour
    const names = list || Object.values(ApexBooks.table).map(x => x.name), out = {W: innerWidth, places: {}}, rc = n => { const r = document.createRange(); r.selectNodeContents(n); return [...r.getClientRects()].filter(q => q.width > .5); }, box = rs => ({l: Math.min(...rs.map(r => r.left)), t: Math.min(...rs.map(r => r.top)), r: Math.max(...rs.map(r => r.right)), b: Math.max(...rs.map(r => r.bottom)), lines: new Set(rs.map(r => Math.round(r.top / 6))).size});
    const P = {heading: () => document.querySelector('#liveCard .lc-name'), trades: () => document.querySelector('#tt tbody tr.t td.bk'), accounts: () => document.querySelectorAll('#liveAccounts .summitAccount b')[1] || document.querySelector('#liveAccounts .summitAccount b'), ...(where || {})};
    for (const [k, f] of Object.entries(P)) { const e = f(); if (!e) { out.places[k] = 'not on the page'; continue; } const old = e.innerHTML, bad = [], cs = getComputedStyle(e); let widest = 0, lines = {}, maxW = '';
      const root = k === 'heading' ? document.querySelector('#liveCard .lc') : k === 'trades' ? e.closest('tr') : e.closest('.summitAccount');
      for (const n of names) { e.textContent = n; const b = box(rc(e)), c = clipBox(e), w = b.r - b.l; if (w > widest) { widest = w; maxW = n; } lines[b.lines] = (lines[b.lines] || 0) + 1; const why = []; if (b.r > c[2] + 1 || b.l < c[0] - 1) why.push('cut by ' + Math.max(b.r - c[2], c[0] - b.l).toFixed(0) + ' px'); if (cs.textOverflow === 'ellipsis' && e.scrollWidth > e.clientWidth + 1) why.push('ends in dots'); if (b.r > document.documentElement.clientWidth) why.push('out of the window');
        const w2 = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let t; while ((t = w2.nextNode())) { if (e.contains(t) || !t.nodeValue.trim() || t.parentElement.closest('.lc-sr') || !t.parentElement.checkVisibility({visibilityProperty: true, opacityProperty: true})) continue; for (const q of rc(t)) { const x = Math.min(q.right, b.r) - Math.max(q.left, b.l), y = Math.min(q.bottom, b.b) - Math.max(q.top, b.t); if (x > 1 && y > 3) { why.push('over "' + t.nodeValue.trim().slice(0, 24) + '" by ' + x.toFixed(0) + 'x' + y.toFixed(0)); break; } } if (why.length > 3) break; }
        if (why.length) bad.push([n, ...why]); }
      e.innerHTML = old; out.places[k] = {tried: names.length, widest: Math.round(widest), room: Math.round(e.clientWidth), font: cs.fontSize + ' ' + cs.fontFamily.split(',')[0], lines, bad: bad.length, first: bad.slice(0, 4), longest: maxW}; }
    return out; };
  return 'ready';
})()
