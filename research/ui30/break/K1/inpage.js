// K1: runs inside the page. Reads only; writes nothing into the page. The runner fetches and empties `__k1.log` every few seconds.
(() => {
  if (window.__k1) return 'already';
  const now = () => performance.now(), wall = () => Date.now();                 // Date = session clock on the test server
  const L = { ev: [], fr: [], sm: [], cv: [], cf: [], misc: [] };
  const st = { samples: 0, gapMax: 0, gaps: [], frames: 0, frameGapMax: 0, frameGaps: [], views: 0, trades: 0, longTasks: 0, longMax: 0 };
  const K = window.__k1 = { L, st, take() { const o = { L: { ...L }, st: { ...st, gaps: st.gaps.splice(0), frameGaps: st.frameGaps.splice(0) } }; for (const k in L) L[k] = []; return o; } };
  const q = s => document.querySelector(s), t = e => e ? (e.textContent || '').replace(/\s+/g, ' ').trim() : null;
  const vis = e => !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
  document.addEventListener('apex:view', () => { st.views++; }); document.addEventListener('apex:trade', () => { st.trades++; });
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) { st.longTasks++; if (e.duration > st.longMax) st.longMax = Math.round(e.duration); } }).observe({ entryTypes: ['longtask'] }); } catch {}

  // ---- every painted frame: the words on the card, the tiles, the small cards, the header lines
  const NODES = { name: '.lc-name', own: '.lc-own', fresh: '.lc-freshw', leg: '.lc-leg', lots: '.lc-lots', near: '.lc-near', time: '.lc-time', total: '.lc-total', word: '.lc-wtext', alt: '.lc-alt', count: '.lc-count', note: '.lc-note',
    plus: '.lc-plus', minus: '.lc-minus', since: '.sct-since', back: '.sct-back', x0: '.sct-x0', ends: '.sct-ends', x1: '.sct-x1', mlabel: '.lc-mlabel', mtag: '.lc-mtag', rs: '.lc-rs', ma: '.lc-ma', mb: '.lc-mb', mc: '.lc-mc', md: '.lc-md',
    now: '.lc-now b', stop: '.lc-stop', target: '.lc-target', foot: '.lc-receipt', proof: '.lc-proof', flash: '#tradeflash', stale: '#stale', daypnl: '#daypnl', cap: '#cap', phase: '#phase', feed: '#feed', tstats: '#tstats', sr: '.lc-sr' };
  const N = {}; const find = () => { for (const k in NODES) N[k] = q(NODES[k]); N.l = [...document.querySelectorAll('.lc-l')]; N.tiles = [...document.querySelectorAll('#liveTiles li')]; N.small = [...document.querySelectorAll('#liveSmall .lc-small > div')]; N.waits = [...document.querySelectorAll('.lc-waits p')]; N.card = q('#liveCard .lc'); N.trades = q('#tt tbody'); N.lights = q('#lights'); N.acc = q('#liveAccounts'); N.rem = q('#oneRemark'); N.pos = q('#pos'); };
  find();
  const was = {}; let pf = now();
  const say = (k, v) => { if (was[k] !== v) { L.fr.push([+now().toFixed(0), wall(), k, v]); was[k] = v; } };
  const frame = () => {
    const n = now(), g = n - pf; pf = n; st.frames++; if (g > st.frameGapMax) st.frameGapMax = Math.round(g); if (g > 300) st.frameGaps.push([Math.round(n), Math.round(g)]);
    if (!N.name || !N.name.isConnected) find();
    for (const k in NODES) { const e = N[k]; if (!e) continue; say(k, e.hidden ? 'HIDDEN:' + t(e) : t(e)); }
    N.l.forEach((e, i) => say('l' + i, t(e)));
    N.tiles.forEach((e, i) => say('tile' + i, [...e.children].map(t).join('|') + '|' + e.className));
    N.small.forEach((e, i) => say('small' + i, [...e.children].map(t).join('|')));
    N.waits.forEach((e, i) => say('wait' + i, t(e)));
    if (N.card) say('data', JSON.stringify(N.card.dataset));
    if (N.total) say('totalcls', N.total.className); if (N.rs) say('rscls', N.rs.className); if (N.leg) say('legcls', N.leg.className);
    if (N.trades) say('ttrows', N.trades.children.length + '/' + t(N.trades.children[0] || N.trades)?.slice(0, 160));
    if (N.lights) say('lights', t(N.lights)); if (N.rem) say('remark', t(N.rem));
    if (st.frames % 15 === 0) { if (N.acc) say('acc', (N.acc.hidden ? 'HIDDEN:' : '') + t(N.acc)?.slice(0, 600)); if (N.pos) say('pos', t(N.pos)?.slice(0, 500)); }
    if (N.card) { let g = ''; for (const e of N.card.querySelectorAll('[style]')) g += e.className + '{' + e.getAttribute('style') + '}'; say('geo', g); }
    if (window.__k1cv) { const c = q('.sct-l'); if (c && c.width) { let right = -1, left = 1e9, h = 0; const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; for (let i = 3; i < d.length; i += 4) if (d[i] > 200) { const x = ((i - 3) / 4) % c.width; if (x > right) right = x; if (x < left) left = x; h = (h * 31 + i + d[i - 1]) >>> 0; } const r = c.getClientRects().length, z = [r, left, right, c.width, h].join('/'); if (z !== K.cz) { K.cz = z; L.cf.push([Math.round(n), wall(), z]); } } }
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);

  // ---- ten times a second: every panel and everything with a name: there, empty, grey, height
  const SEL = 'section,article,aside,details,.panel,.card,[id]:not(script):not(style):not(option):not(path):not(g),#liveCard *,#liveTiles li,#liveSmall .lc-small > div';
  const names = new WeakMap(), kept = new Map(); let prev = now(), redraws = 0;
  const nm = e => { let x = names.get(e); if (x) return x; if (e.id) x = '#' + e.id; else { const p = e.parentElement?.closest('[id]'), c = [...e.classList].slice(0, 2).join('.'), all = p ? [...p.querySelectorAll(e.tagName)] : []; x = (p ? '#' + p.id + ' ' : '') + e.tagName.toLowerCase() + (c ? '.' + c : '') + '[' + all.indexOf(e) + ']'; } names.set(e, x); return x; };
  // computed styles are asked once per element and look: a whole look costs a few milliseconds
  let memo = new Map();
  const st1 = x => { let m = memo.get(x); if (m) return m; const cs = getComputedStyle(x), p = x.parentElement && x.parentElement !== document.documentElement ? st1(x.parentElement) : { o: 1, g: 0 };
    let g = p.g; if (cs.filter !== 'none') { const q1 = /(grayscale|saturate|brightness)\(([\d.]+)(%?)\)/g.exec(cs.filter); if (q1) { const v = q1[2] / (q1[3] ? 100 : 1); if (q1[1] === 'grayscale') g = Math.max(g, v); else if (v < 1) g = Math.max(g, 1 - v); } }
    m = { o: p.o * +cs.opacity, g, vis: cs.visibility !== 'hidden' }; memo.set(x, m); return m; };
  const greyOf = m => m.o < .75 ? 'faded ' + m.o.toFixed(2) : m.g > .2 ? 'greyed ' + m.g.toFixed(2) : '';
  const DRAWN = new Set(['CANVAS', 'SVG', 'I', 'U', 'S', 'EM']);
  let dirty = true; new MutationObserver(() => { dirty = true; }).observe(document.documentElement, { subtree: true, childList: true, attributes: true, characterData: true });
  const list = []; const walk = e => { if (e.nodeType !== 1 || SKIP.has(e.tagName)) return; if (e.matches(SEL)) list.push(e); if (e.tagName === 'DETAILS' && !e.open) { const s = e.querySelector(':scope > summary'); if (s) walk(s); return; } if (e.hidden) return; for (let c = e.firstElementChild; c; c = c.nextElementSibling) walk(c); }, SKIP = new Set(['SCRIPT', 'STYLE', 'OPTION', 'path', 'g']);
  const look = () => {
    const c0 = (window.__vt?.real.now ?? now)(), n = now(), gap = n - prev; prev = n; st.samples++; if (gap > st.gapMax) st.gapMax = Math.round(gap); if (gap > 500) st.gaps.push([Math.round(n), Math.round(gap)]);
    if (!dirty && st.samples > 2) { st.same = (st.same || 0) + 1; return; } dirty = false; list.length = 0; walk(document.body); st.elements = list.length;
    const seen = new Set(), W = wall(); memo = new Map();
    for (const e of list) {
      const r = e.getBoundingClientRect(), v0 = r.width > 0 && r.height > 0, m = v0 ? st1(e) : null, on = v0 && m.vis, who = nm(e);
      if (seen.has(who) || !kept.has(who) && on && (r.width < 40 || r.height < 10)) continue; seen.add(who);
      const v = { e, hidden: !on, empty: on && !DRAWN.has(e.tagName.toUpperCase()) && !(e.textContent || '').trim() && !e.querySelector('canvas,svg,img'), grey: on ? greyOf(m) : '', h: Math.round(r.height), y: Math.round(r.top + scrollY) }, o = kept.get(who);
      if (o) {
        if (o.e !== e) redraws++;
        if (o.hidden !== v.hidden) L.ev.push([Math.round(n), W, who, v.hidden ? 'VANISHED' : 'APPEARED', v.hidden ? o.h : v.h]);
        else if (!v.hidden) { if (o.empty !== v.empty) L.ev.push([Math.round(n), W, who, v.empty ? 'EMPTIED' : 'FILLED', '']); if (!o.grey !== !v.grey) L.ev.push([Math.round(n), W, who, v.grey ? 'GREYED' : 'UNGREYED', v.grey]); if (Math.abs(o.h - v.h) > 2) L.ev.push([Math.round(n), W, who, 'HEIGHT', o.h + '->' + v.h]); if (e.id && Math.abs(o.y - v.y) > 2 && /^(liveCard|liveTiles|liveSmall|sessionTrades|lights|oneRemark|liveAccounts|folds|fold-.*)$/.test(e.id)) L.ev.push([Math.round(n), W, who, 'MOVED', o.y + '->' + v.y]); }
      } else if (st.samples > 1 && !v.hidden) L.ev.push([Math.round(n), W, who, 'APPEARED', v.h]);
      kept.set(who, v);
    }
    for (const [who, o] of kept) if (!seen.has(who)) { if (!o.hidden) L.ev.push([Math.round(n), W, who, 'VANISHED', o.h]); kept.delete(who); }
    st.redraws = redraws; st.watched = kept.size; st.lookMs = (st.lookMs || 0) + ((window.__vt?.real.now ?? now)() - c0);
  };
  setInterval(look, window.__k1look || 100); look();
  K.end = () => [...kept].map(([w, o]) => [w, o.hidden ? 'hidden' : o.empty ? 'empty' : o.grey || 'ok', o.h, o.y]);

  // ---- five times a second: the two views, the publication's own numbers, what is printed
  let pj = {};
  const sample = () => {
    const c1 = (window.__vt?.real.now ?? now)(), o = {}; let v = null, tr = null; try { v = window.ApexInsights?.view?.(); } catch (e) { o.vErr = String(e); } try { tr = window.ApexTrade?.view?.(); } catch (e) { o.tErr = String(e); }
    if (v) { Object.assign(o, { vk: v.key, vh: v.held, vf: v.fill, vleg: v.strike + ' ' + v.side, vat: v.at, vst: v.state, vtot: v.total, vsh: v.shown, vw: v.word, vt: v.tone, va: v.answered, vp: v.possible, vn: v.note, vsale: v.sale ? [v.sale.net, v.sale.units, v.sale.of, v.sale.est] : null, vcost: v.cost ? [v.cost.rs, v.cost.points] : null, vstk: v.stocks?.line, vq: v.queue?.line, vlv: v.levels?.line, vavw: (v.avwap || []).map(x => x.state).join(',') });
      v.rows.forEach((r, i) => { o['r' + i] = [r.id, r.points, r.state, r.counted, r.value]; }); }
    if (tr) for (const k of ['status', 'src', 'name', 'strike', 'side', 'lots', 'units', 'paid', 'now', 'netRs', 'netPct', 'bestRs', 'best', 'stop', 'stopKind', 'target', 'floor', 'near', 'heldS', 'leavesInS', 'fill', 'state', 'why', 'key', 'niftyToStop']) o['t_' + k] = tr[k];
    if (tr) { o.t_receipt = tr.receipt ? tr.receipt.text : null; o.t_today = JSON.stringify(tr.today); }
    const s = typeof S !== 'undefined' ? S : null;
    if (s) { const p = s.pos; Object.assign(o, { s_pub: s.published_s, s_now: s.now, s_spot: s.spot, s_pend: s.pos_pending ? JSON.stringify(s.pos_pending) : null, s_ntr: (s.trades || []).length, s_tr0: s.trades?.[0] ? JSON.stringify([s.trades[0].src, s.trades[0].strike, s.trades[0].rr, s.trades[0].t_in, s.trades[0].t_out, s.trades[0].net_rs, s.trades[0].pnl_rs]) : null, s_day: s.book?.acct?.day_rs ?? null, s_csrc: s.conductor?.src ?? null, s_owner: s.conductor?.owner ?? null });
      if (p) Object.assign(o, { p_src: p.src, p_key: p.key, p_tin: p.t_in, p_last: p.last, p_tick: typeof last !== "undefined" ? last[p.id] ?? null : null, p_fe: p.fill_entry, p_qty: p.qty, p_fee: p.buy_fee, p_entry: p.entry, p_hold: p.hold_s, p_best: p.best_prem, p_stale: !!p.mark_stale, p_lock: p.lock_armed ? p.lock_floor : null });
      else for (const k of ['p_src', 'p_key', 'p_tin', 'p_last', 'p_fe', 'p_qty', 'p_fee', 'p_entry', 'p_hold', 'p_best', 'p_stale', 'p_lock']) o[k] = null; }
    for (const [k, sel] of [['d_name', '.lc-name'], ['d_total', '.lc-total'], ['d_word', '.lc-wtext'], ['d_alt', '.lc-alt'], ['d_rs', '.lc-rs'], ['d_leg', '.lc-leg'], ['d_time', '.lc-time'], ['d_plus', '.lc-plus'], ['d_minus', '.lc-minus'], ['d_count', '.lc-count'], ['d_now', '.lc-now b'], ['d_stop', '.lc-stop'], ['d_target', '.lc-target'], ['d_mc', '.lc-mc'], ['d_md', '.lc-md'], ['d_ma', '.lc-ma'], ['d_mb', '.lc-mb'], ['d_since', '.sct-since'], ['d_x0', '.sct-x0'], ['d_own', '.lc-own'], ['d_lots', '.lc-lots']]) o[k] = t(q(sel));
    o.d_sumvis = (() => { const e = q('.lc-sum'); return e ? getComputedStyle(e).visibility : null; })();
    o.d_tiles = JSON.stringify([...document.querySelectorAll('#liveTiles li b')].map(t)); o.d_tsub = JSON.stringify([...document.querySelectorAll('#liveTiles li small')].map(t)); o.d_tcls = JSON.stringify([...document.querySelectorAll('#liveTiles li')].map(e => e.className));
    o.d_shows = q('#liveCard .lc')?.dataset.shows; o.d_status = q('#liveCard .lc')?.dataset.status; o.d_tcl = q('.lc-total')?.className; o.d_rscl = q('.lc-rs')?.className;
    const diff = {}; let any = false; for (const k in o) { const x = JSON.stringify(o[k]); if (pj[k] !== x) { pj[k] = x; diff[k] = o[k]; any = true; } }
    L.sm.push([Math.round(now()), wall(), any ? diff : 0]); st.sampleMs = (st.sampleMs || 0) + ((window.__vt?.real.now ?? now)() - c1);
  };
  setInterval(sample, 200); sample();

  // ---- once a second: does the drawing of the line change; how far right does the bright line reach
  let ph = null;
  setInterval(() => { const c = q('.sct-l'); if (!c || !c.width) return; let h = 0, right = -1; try { const g = c.getContext('2d'), d = g.getImageData(0, 0, c.width, c.height).data; for (let i = 0; i < d.length; i += 4) { if (d[i + 3] > 200) { h = (h * 31 + d[i] * 3 + d[i + 1] * 5 + d[i + 2] * 7 + i) >>> 0; const x = (i / 4) % c.width; if (x > right) right = x; } } } catch (e) { h = -1; } if (h !== ph) { ph = h; L.cv.push([Math.round(now()), wall(), h, right, c.width]); } }, 1000);
  return 'on';
})()
