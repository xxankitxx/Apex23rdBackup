// K2: runs inside the page, reads only. Texts of the first screen (every painted frame), ten looks a second at every panel (there, empty, grey, its own
// state word), five samples a second of the two views. Times are true session seconds.
(() => {
  if (window.__k5) return 'already';
  const V = window.__vt, now = () => +(V ? V.now : Date.now() / 1000).toFixed(2), L = { fr: [], ev: [], sm: [] }, st = { looks: 0, frames: 0, elements: 0, gapMax: 0 };
  const K = window.__k5 = { L, st, take() { const o = { ...L }; for (const k in L) L[k] = []; return o; } };
  const q = s => document.querySelector(s), t = e => e ? (e.textContent || '').replace(/\s+/g, ' ').trim() : null;
  const NODES = { name: '.lc-name', own: '.lc-own', fresh: '.lc-freshw', leg: '.lc-leg', time: '.lc-time', total: '.lc-total', word: '.lc-wtext', alt: '.lc-alt', count: '.lc-count', note: '.lc-note', since: '.sct-since', mlabel: '.lc-mlabel', mtag: '.lc-mtag', rs: '.lc-rs', ma: '.lc-ma', mb: '.lc-mb', mc: '.lc-mc', md: '.lc-md',
    now: '.lc-now b', stop: '.lc-stop', target: '.lc-target', foot: '.lc-receipt', proof: '.lc-proof', flash: '#tradeflash', stale: '#stale', daypnl: '#daypnl', cap: '#cap', phase: '#phase', feed: '#feed', tstats: '#tstats', pbtag: '#pbtag', pbfrozen: '#pbfrozen', clock: '#clock', spot: '#spot', fut: '#fut', vix: '#vix', atmce: '#atmce', atmpe: '#atmpe' };
  let N = {}; const find = () => { N = {}; for (const k in NODES) N[k] = q(NODES[k]); N.card = q('#liveCard .lc'); N.tiles = [...document.querySelectorAll('#liveTiles li')]; N.small = [...document.querySelectorAll('#liveSmall .lc-small > div')]; };
  const was = {}, say = (k, v) => { if (was[k] !== v) { L.fr.push([now(), k, v]); was[k] = v; } };
  const words = () => { if (!N.name || !N.name.isConnected) find();
    for (const k in NODES) { const e = N[k]; if (e) say(k, (e.hidden ? 'HIDDEN:' : '') + t(e)); }
    N.tiles.forEach((e, i) => say('tile' + i, [...e.children].map(t).join('|') + '|' + e.className)); N.small.forEach((e, i) => say('small' + i, [...e.children].map(t).join('|')));
    if (N.card) say('data', JSON.stringify(N.card.dataset)); if (N.total) say('totalcls', N.total.className); if (N.rs) say('rscls', N.rs.className); say('body', document.body.className); };
  const frame = () => { st.frames++; words(); requestAnimationFrame(frame); }; requestAnimationFrame(frame); setInterval(() => { if (document.hidden) words(); }, 1000);
  // panels
  const SEL = 'section,article,aside,details,.panel,.card,[id]:not(script):not(style):not(option):not(path):not(g),#liveCard *,#liveTiles li,#liveSmall .lc-small > div,[data-pstate]', names = new WeakMap(), kept = new Map();
  const nm = e => { let x = names.get(e); if (x) return x; if (e.id) x = '#' + e.id; else { const p = e.parentElement?.closest('[id]'), c = [...e.classList].slice(0, 2).join('.'), all = p ? [...p.querySelectorAll(e.tagName)] : []; x = (p ? '#' + p.id + ' ' : '') + e.tagName.toLowerCase() + (c ? '.' + c : '') + '[' + all.indexOf(e) + ']'; } names.set(e, x); return x; };
  let memo = new Map(); const st1 = x => { let m = memo.get(x); if (m) return m; const cs = getComputedStyle(x), p = x.parentElement && x.parentElement !== document.documentElement ? st1(x.parentElement) : { o: 1, g: 0 }; let g = p.g; if (cs.filter !== 'none') { const q1 = /(grayscale|saturate|brightness)\(([\d.]+)(%?)\)/g.exec(cs.filter); if (q1) { const v = q1[2] / (q1[3] ? 100 : 1); if (q1[1] === 'grayscale') g = Math.max(g, v); else if (v < 1) g = Math.max(g, 1 - v); } } m = { o: p.o * +cs.opacity, g, vis: cs.visibility !== 'hidden' }; memo.set(x, m); return m; };
  const greyOf = m => m.o < .75 ? 'faded ' + m.o.toFixed(2) : m.g > .2 ? 'greyed ' + m.g.toFixed(2) : '', DRAWN = new Set(['CANVAS', 'SVG', 'I', 'U', 'S', 'EM']), SKIP = new Set(['SCRIPT', 'STYLE', 'OPTION', 'path', 'g']);
  const list = []; const walk = e => { if (e.nodeType !== 1 || SKIP.has(e.tagName)) return; if (e.matches(SEL)) list.push(e); if (e.tagName === 'DETAILS' && !e.open) { const s = e.querySelector(':scope > summary'); if (s) walk(s); return; } if (e.hidden) return; for (let c = e.firstElementChild; c; c = c.nextElementSibling) walk(c); };
  let dirty = true; new MutationObserver(() => { dirty = true; }).observe(document.documentElement, { subtree: true, childList: true, attributes: true, characterData: true });
  const look = () => { st.looks++; if (!dirty && st.looks > 2) return; dirty = false; list.length = 0; walk(document.body); st.elements = list.length; const seen = new Set(), W = now(); memo = new Map();
    for (const e of list) { const r = e.getBoundingClientRect(), v0 = r.width > 0 && r.height > 0, m = v0 ? st1(e) : null, on = v0 && m.vis, who = nm(e); if (seen.has(who) || !kept.has(who) && on && (r.width < 40 || r.height < 10)) continue; seen.add(who);
      const v = { hidden: !on, empty: on && !DRAWN.has(e.tagName.toUpperCase()) && !(e.textContent || '').trim() && !e.querySelector('canvas,svg,img'), grey: on ? greyOf(m) : '', h: Math.round(r.height), ps: e.dataset?.pstate || '' }, o = kept.get(who);
      if (o) { if (o.hidden !== v.hidden) L.ev.push([W, who, v.hidden ? 'VANISHED' : 'APPEARED', v.hidden ? o.h : v.h]); else if (!v.hidden) { if (o.empty !== v.empty) L.ev.push([W, who, v.empty ? 'EMPTIED' : 'FILLED', '']); if (!o.grey !== !v.grey) L.ev.push([W, who, v.grey ? 'GREYED' : 'UNGREYED', v.grey]); if (Math.abs(o.h - v.h) > 2) L.ev.push([W, who, 'HEIGHT', o.h + '->' + v.h]); } if (o.ps !== v.ps) L.ev.push([W, who, 'STATE', o.ps + '->' + v.ps]); }
      else if (st.looks > 1 && !v.hidden) L.ev.push([W, who, 'APPEARED', v.h]); kept.set(who, v); }
    for (const [who, o] of kept) if (!seen.has(who)) { if (!o.hidden) L.ev.push([W, who, 'VANISHED', o.h]); kept.delete(who); } };
  setInterval(look, 100); look();
  K.panels = () => [...kept].map(([w, o]) => [w, o.hidden ? 'hidden' : o.empty ? 'empty' : o.grey || 'ok', o.h, o.ps]);
  // the views
  let pj = {}; const sample = () => { const o = {}; let v = null, tr = null; try { v = window.ApexInsights?.view?.(); } catch (e) { o.vErr = String(e); } try { tr = window.ApexTrade?.view?.(); } catch (e) { o.tErr = String(e); }
    if (v) { Object.assign(o, { vk: v.key, vh: v.held, vf: v.fill, vst: v.state, vtot: v.total, vw: v.word, va: v.answered, vp: v.possible, vn: v.note, vat: v.at, vsale: v.sale ? 1 : 0 }); (v.rows || []).forEach((r, i) => { o['r' + i] = [r.id, r.points, r.state, r.counted]; }); }
    if (tr) for (const k of ['status', 'src', 'strike', 'side', 'paid', 'now', 'netRs', 'netPct', 'best', 'bestRs', 'stop', 'target', 'floor', 'near', 'heldS', 'leavesInS', 'fill', 'state', 'why']) o['t_' + k] = tr[k];
    const s = typeof S !== 'undefined' ? S : null; if (s) { const p = s.pos; Object.assign(o, { s_pub: s.published_s, s_now: s.now, s_feed: s.feed, s_phase: s.phase, p_last: p?.last ?? null, p_tick: p && typeof last !== 'undefined' ? last[p.id] ?? null : null, p_stale: p ? !!p.mark_stale : null, black: s.blackout?.on ? s.blackout.why : '' }); }
    const diff = {}; let any = false; for (const k in o) { const x = JSON.stringify(o[k]); if (pj[k] !== x) { pj[k] = x; diff[k] = o[k]; any = true; } } if (any) L.sm.push([now(), diff]); };
  setInterval(sample, 200); sample();
  // a picture in words: every visible piece of text with where it stands, for comparing with a page that had no fault
  K.text = () => { const out = {}; const go = e => { if (e.nodeType !== 1 || SKIP.has(e.tagName) || e.hidden) return; const cs = getComputedStyle(e); if (cs.display === 'none') return; let own = ''; for (const c of e.childNodes) if (c.nodeType === 3) own += c.nodeValue; own = own.replace(/\s+/g, ' ').trim(); if (own) { let k = nm(e), n = 1; while (k in out) k = nm(e) + '~' + ++n; out[k] = own; } if (e.tagName === 'DETAILS' && !e.open) { const s = e.querySelector(':scope > summary'); if (s) go(s); return; } for (let c = e.firstElementChild; c; c = c.nextElementSibling) go(c); }; go(document.body); return out; };
  return 'on';
})()
