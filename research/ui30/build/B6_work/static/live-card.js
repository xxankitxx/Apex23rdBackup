// The live card and its nine tiles (#liveCard). DISPLAY ONLY: it draws what ApexInsights.view() and ApexTrade.view() give.
// It computes no score and no rule. Four promises:
//   1. The same boxes, in the same places and heights, in every state. Nothing is hidden, added or rebuilt.
//   2. An old value stays, dated. After 60 s it turns hollow, says OLD and the time, and no word stands beside it.
//   3. A score is shown only for the option and the purchase it was made for. Otherwise the place says WAITING.
//   4. FOR minus AGAINST is printed only when the tiles really add up to the total.
(function (root) {
  'use strict';
  const LIM = Object.freeze({ tag: 3, old: 60, say: 10, save: 5 });        // seconds
  const STORE = 'apex.liveCard.v1', DASH = '–';
  // Fallback names, only until the score's own names arrive. Same nine, same order as the score's list.
  const NINE = [['evidence', 'Market evidence'], ['forecast', 'Option forecast'], ['conditions', 'Market push'], ['sidenow', 'Day direction'], ['books', 'Other books'],
    ['sidewatch', 'Option chart'], ['premium', 'Option holding up'], ['desks', 'Past patterns'], ['lab', 'Next 2 minutes']];
  const HELD_ONLY = new Set(['conditions', 'books', 'desks']);

  const num = x => typeof x === 'number' && Number.isFinite(x), txt = x => typeof x === 'string' ? x.trim() : '';
  const inr = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 }), two = n => (n < 10 ? '0' : '') + n;
  const sg = v => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v);
  const rs = v => { const r = Math.round(v); return (r > 0 ? '+₹' : r < 0 ? '−₹' : '₹') + inr.format(Math.abs(r)); };
  const px = v => num(v) ? (Math.abs(v) >= 2000 ? inr.format(v) : v.toFixed(2)) : DASH;
  const clock = at => { if (!num(at)) return ''; const s = Math.floor(at + 19800) % 86400; return [s / 3600, s / 60 % 60, s % 60].map(n => two(Math.floor(n))).join(':'); };
  const span = s => { s = Math.max(0, Math.floor(s)); return s < 60 ? s + 's' : s < 3600 ? Math.floor(s / 60) + 'm ' + two(s % 60) + 's' : Math.floor(s / 3600) + 'h ' + two(Math.floor(s / 60) % 60) + 'm'; };
  const ago = s => s < 90 ? Math.round(s) + ' s' : Math.round(s / 60) + ' min';
  const secs = at => num(at) ? at > 1e11 ? at / 1000 : at : null;
  const side = s => /^(CE|CALL|C)$/i.test(txt(s)) ? 'CALL' : /^(PE|PUT|P)$/i.test(txt(s)) ? 'PUT' : '';
  const MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ');
  const day = e => { const m = /^(\d{4})-(\d\d)-(\d\d)/.exec(txt(e)); return m ? +m[3] + ' ' + (MON[m[2] - 1] || '') : txt(e); };
  // One spelling for the state, whichever helper gave it (LIVE, WAITING, OLD, PAUSED, NOT NOW, FAILED).
  const state = s => { const q = txt(s).toUpperCase(); return /^LIVE/.test(q) ? 'live' : /^OLD/.test(q) ? 'old' : /^PAUSED/.test(q) ? 'paused' : /^(NOT NOW|NONE|NO )/.test(q) ? 'none' : /^FAILED/.test(q) ? 'failed' : 'waiting'; };
  const leg = o => o && num(+o.strike) && +o.strike > 0 && side(o.side) ? +o.strike + ' ' + side(o.side) : '';
  const parse = s => { const m = /^([+\-−]?)(\d+(?:\.\d+)?)$/.exec(txt(s)); return m ? (m[1] && m[1] !== '+' ? -1 : 1) * m[2] : null; };

  const like = (a, b) => a == null || b == null || a === '' || b === '' || typeof a !== typeof b ? true : num(a) ? Math.abs(secs(a) - secs(b)) < 5 : a === b;
  const iso = e => (/^\d{4}-\d\d-\d\d/.exec(txt(e)) || [''])[0];
  // The score and the trade speak of the same option and the same purchase.
  const same = (v, t) => !!v && !!t && leg(v) !== '' && leg(v) === leg(t) && like(iso(v.expiry), iso(t.expiry)) && like(v.fill, t.fill);
  const keyOf = t => [leg(t), iso(t.expiry), num(t.fill) ? Math.round(secs(t.fill)) : t.fill ?? ''].join('|');
  const bought = (t, at) => { const f = secs(t.fill); return num(f) && f > 1e9 ? f : num(t.heldS) && num(at) ? at - t.heldS : null; };

  // The rows whose points make the printed total: all that carry points, or only those answering now. No match: null.
  function parts(rows, shown) {
    const T = parse(shown); if (T == null) return null;
    for (const pick of [rows.filter(r => num(r.points)), rows.filter(r => num(r.points) && state(r.state) === 'live')]) {
      if (!pick.length) continue;
      const sum = pick.reduce((s, r) => s + r.points, 0);
      if (Math.abs(sum - T) < (Number.isInteger(T) ? 1e-6 : 1)) return { ids: new Set(pick.map(r => r.id)), plus: pick.reduce((s, r) => s + Math.max(0, r.points), 0), minus: -pick.reduce((s, r) => s + Math.min(0, r.points), 0) };
    }
    return null;
  }

  // v: the score's view or null. t: the trade's view or null. c: {vAge, tAge, kept, points, names, now}, ages in seconds.
  // kept: the last score of THIS purchase. points: the last points each reading gave for this option.
  function model(v, t, c) {
    const st = t ? t.status : v?.held ? 'held' : 'flat', names = c.names || {}, name = q => txt(names.name?.(q)) || txt(q), short = q => txt(names.short?.(q)) || name(q);
    const held = st === 'held', done = st === 'sold' || st === 'closed' && !!t?.src && !!leg(t), wait = st === 'pending', shut = st === 'closed';
    const m = { status: done && !shut ? 'sold' : st };
    // ---- whose trade
    m.own = held ? '● HOLDING' : wait ? '◔ SIGNAL, NOT BOUGHT YET' : shut ? '■ MARKET CLOSED' : done ? '■ SOLD' : '○ NOT BOUGHT';
    m.name = t?.src && (held || wait || done) ? name(t.src) : held ? 'Trade open' : shut ? 'Market closed' : 'No trade open';
    m.what = t?.src && (held || wait || done) ? txt(names.what?.(t.src)) : '';
    const o = held && !t ? v : held || wait || done ? t : v;
    m.leg = leg(o) || 'No option yet'; m.side = side(o?.side); m.dashed = !(held || done);
    m.lots = held || wait || done ? [num(t?.lots) ? t.lots + (t.lots === 1 ? ' lot' : ' lots') : '', num(t?.units) ? inr.format(t.units) + ' units' : '', o?.expiry ? 'expires ' + day(o.expiry) : ''].filter(Boolean).join(' · ') :
      leg(o) ? 'best candidate, not bought' : 'waiting for a candidate';
    m.time = held ? [num(t?.heldS) ? 'Held ' + span(t.heldS) : '', num(t?.leavesInS) ? 'leaves in ' + span(t.leavesInS) : ''].filter(Boolean).join(' · ') :
      done ? num(t.heldS) ? 'Was held ' + span(t.heldS) : '' : shut ? '' : txt(t?.buysUntil) ? 'Buys until ' + txt(t.buysUntil) : '';
    m.near = held && t?.near === 'stop' ? 'stop' : held && t?.near === 'target' ? 'target' : '';

    // ---- the score: this option's own, or the last one of this purchase, or nothing
    let s = null, sAge = null, dated = false;
    const mine = !v ? false : held ? !t ? !!v.held : !!v.held && same(v, t) : wait ? !v.held && same({ ...v, fill: null }, { ...t, fill: null }) : !done && !shut && !v.held;
    if (mine && num(v.total)) { s = v; sAge = num(c.vAge) ? c.vAge : 0; }
    else if ((held || done) && c.kept) { s = c.kept; dated = true; }
    const vs = !v ? 'waiting' : state(v.state), hard = !!s && !done && (dated || sAge > LIM.old || vs === 'old' || vs === 'failed'), paused = !!s && !done && !hard && vs === 'paused';
    const aged = !!s && !done && !hard && sAge >= LIM.tag;
    m.total = s ? txt(s.shown) || sg(Math.round(s.total) + 0) : DASH; m.num = s ? s.total : null;
    m.tone = !s ? 'none' : ['for', 'split', 'against'].includes(s.tone) ? s.tone : s.total >= 20 ? 'for' : s.total <= -20 ? 'against' : 'split';
    m.hollow = hard; const icon = { for: '▲ ', split: '◆ ', against: '▼ ', none: '' }[m.tone], when = s ? clock(secs(s.at)) : '';
    m.word = !s ? mine && v.thin ? 'TOO FEW ANSWERS' : shut ? 'CLOSED' : 'WAITING' : done ? 'AT THE SALE' : hard ? 'OLD ' + when : paused ? 'PAUSED ' + when : txt(s.word) ? icon + txt(s.word) : 'NO WORD YET';
    m.wordTone = !s ? 'none' : done ? 'done' : hard || paused ? 'old' : m.tone;
    m.count = s && num(s.answered) && num(s.possible) ? `${s.answered} of ${s.possible} answered` : mine && num(v.answered) && num(v.possible) ? `${v.answered} of ${v.possible} answered` : '';
    m.age = aged ? ago(sAge) + ' old' : ''; m.note = s && !done && !hard && !aged ? txt(s.note) : '';
    m.pct = s ? Math.max(0, Math.min(100, (s.total + 100) / 2)) : null;

    // ---- nine tiles
    const src = s || (mine ? v : null), list = Array.isArray(src?.rows) ? src.rows : [], add = s ? parts(list, m.total) : null, share = add ? Math.max(1, 100 / Math.max(1, add.ids.size)) : 12;
    m.plus = add ? add.plus : null; m.minus = add ? add.minus : null;
    m.tiles = NINE.map(([id, plain], i) => {
      const r = list.find(q => q?.id === id) || (list[i] && !NINE.some(n => n[0] === list[i].id) ? list[i] : null), was = c.points?.[id], rs1 = r ? state(r.state) : 'waiting';
      const out = { name: txt(r?.name) || plain, text: DASH, tone: 'none', sub: '', bar: 0, hollow: false };
      const put = (p, hollow) => { p = Math.round(p) + 0; out.text = (p > 0 ? '▲ ' : p < 0 ? '▼ ' : '● ') + (sg(p) || '0'); out.tone = p > 0 ? 'for' : p < 0 ? 'against' : 'even'; out.bar = Math.max(-1, Math.min(1, p / share)); out.hollow = hollow; };
      const inTotal = r && num(r.points) && (!add || add.ids.has(r.id)), age1 = num(r?.ageMs) ? r.ageMs / 1000 : null;
      if (inTotal) { put(r.points, hard); if (!done && !hard && (rs1 === 'old' || rs1 === 'paused') && age1 != null) out.sub = ago(age1) + ' old'; }
      else if (r && !done && num(r.points)) { put(r.points, true); out.sub = 'not counted'; }
      else if (was && s && !done && rs1 !== 'none') { put(was.p, true); out.sub = 'not counted · ' + ago(Math.max(0, c.now - was.at)); }
      else out.sub = shut && !done ? '' : !held && !done && HELD_ONLY.has(id) ? 'after the buy' : done ? 'no answer' : rs1 === 'none' ? 'no side now' : rs1 === 'failed' ? 'not working' : rs1 === 'live' ? 'no answer' : 'waiting';
      return out;
    });

    // ---- the money
    const ts = !t ? 'waiting' : state(t.state), tAge = num(c.tAge) ? c.tAge : null, tHard = !!t && held && (ts === 'old' || tAge > LIM.old), tTag = held && !tHard && tAge >= LIM.tag ? ago(tAge) + ' old' : '';
    const M = m.money = { label: '', text: DASH, tone: 'none', hollow: tHard, tag: tHard ? 'OLD ' + clock(c.now - tAge) : tTag, a: '', b: '', c: '', aTone: '' };
    const show = v1 => { if (num(v1)) { M.text = rs(v1); M.tone = Math.round(v1) > 0 ? 'for' : Math.round(v1) < 0 ? 'against' : 'even'; } };
    if (held) {
      M.label = 'PROFIT AFTER CHARGES'; show(t?.netRs);
      M.a = num(t?.netPct) ? sg(+t.netPct.toFixed(1)) + ' %' : ''; M.aTone = M.tone; M.b = num(t?.bestRs) ? 'best ' + rs(t.bestRs) : '';
      const q = mine ? v.sale : null, k = mine ? v.cost : null;
      M.c = q && num(q.net) ? `If sold now ${rs(q.net)}${num(q.units) && num(q.of) ? q.units >= q.of ? ' · all ' + inr.format(q.of) + ' units' : ` · bids seen for ${inr.format(q.units)} of ${inr.format(q.of)}` : ''}` : 'If sold now: waiting for bids';
      M.d = k && num(k.rs) ? `Cost in and out ₹${inr.format(Math.round(Math.abs(k.rs)))}${num(k.points) ? ' · ' + Math.abs(k.points).toFixed(1) + ' points' : ''}` : 'Cost in and out: not known yet';
    } else if (done) {
      M.label = 'RESULT AFTER CHARGES'; show(t.netRs); M.a = num(t.netPct) ? sg(+t.netPct.toFixed(1)) + ' %' : ''; M.aTone = M.tone; M.b = num(t.bestRs) ? 'best ' + rs(t.bestRs) : '';
      M.c = `Bought ${px(t.paid)} · sold ${px(t.now)}`; M.d = today(t);
    } else {
      M.label = 'TODAY AFTER CHARGES'; show(t?.today?.rs); M.a = ''; M.b = won(t); M.c = wait ? 'No money in this yet' : 'No money in a trade'; M.d = '';
    }
    // ---- stop, paid, now, target; without a trade, how near the two live books are
    m.rail = held ? rail(t) : null;
    m.waits = held ? [] : (Array.isArray(t?.waits) ? t.waits : []).slice(0, 2).map(w => ({ name: short(w.src).toUpperCase(), side: side(w.side), used: !!w.used,
      text: txt(w.text) || (w.used ? 'done for today' : num(w.points) ? Math.round(w.points) + ' points away' : 'no signal near'), points: num(w.points) && !w.used ? Math.abs(w.points) : null }));
    const list2 = Array.isArray(t?.skipped) ? t.skipped : [];
    m.skips = { count: list2.length, rows: list2.slice(-3).reverse().map(k => ({ head: [typeof k.at === 'number' ? clock(secs(k.at)).slice(0, 5) : txt(k.at).slice(0, 5), short(k.src), side(k.side)].filter(Boolean).join(' '), why: txt(k.why) })) };
    m.pane = held || done ? 'line' : 'skips'; m.final = done;
    m.foot = t?.receipt && !held ? txt(t.receipt.text) : ''; m.footMore = t?.receipt && !held ? txt(t.receipt.detail) : '';
    m.proof = held || done ? 'Not proven · sells nothing' : 'Not proven · buys nothing';
    // ---- the header light: the worse of the two
    const bad = held && (tHard || hard), pause = held && (ts === 'paused' || paused) || !held && vs === 'paused' && !done && !shut;
    m.fresh = shut || done ? 'Final' : bad ? 'OLD' : pause ? 'PAUSED' : !t && !v ? 'WAITING' : aged || tTag ? ago(Math.max(aged ? sAge : 0, tTag ? tAge : 0)) + ' old' : 'Live';
    m.freshTone = shut || done ? 'done' : m.fresh === 'Live' ? 'live' : 'old';
    // ---- said aloud only when one of these words changes, never with the figures
    m.say = [m.own.slice(2).toLowerCase(), m.name, held || wait || done ? m.leg : '', s && !hard && !paused && !done && txt(s.word) ? txt(s.word).toLowerCase() : hard ? 'score is old' : paused ? 'score is paused' : '', m.near ? 'near the ' + m.near : ''].filter(Boolean).join(', ');
    return m;
  }
  const won = t => num(t?.today?.won) && num(t?.today?.lost) ? `${t.today.won} won · ${t.today.lost} lost` : '';
  const today = t => num(t?.today?.rs) ? `Today ${rs(t.today.rs)}${won(t) ? ' · ' + won(t) : ''}` : '';

  // Marks in per cent of the bar. A stop that is a Nifty level is not on the option's price scale: it is written, never placed there.
  function rail(t) {
    if (!t) return { marks: [], now: null, nowText: 'Waiting for the trade', left: '', right: '' };
    const index = /nifty|index|spot/i.test(txt(t.stopKind)) || num(t.stop) && num(t.now) && t.stop > 5 * t.now, kind = index ? 'NIFTY ' : '';
    const out = { index, marks: [], left: num(t.stop) ? `STOP ${kind}${px(t.stop)}` : 'STOP not set yet', right: num(t.target) ? `TARGET ${kind}${px(t.target)}` : 'NO FIXED TARGET', now: null, nowText: num(t.now) ? 'NOW ' + px(t.now) : 'NOW ' + DASH };
    const lv = [['PAID', t.paid], ['FLOOR', t.floor]].filter(x => num(x[1]) && x[1] > 0);
    const all = [...lv.map(x => x[1]), t.now, ...(index ? [] : [t.stop, t.target])].filter(x => num(x) && x > 0);
    if (!num(t.now) || all.length < 2) return out;
    let lo = Math.min(...all), hi = Math.max(...all); if (hi - lo < .02 * t.now) { const mid = (hi + lo) / 2; lo = mid - .01 * t.now; hi = mid + .01 * t.now; }
    if (index || !num(t.stop)) lo -= .12 * (hi - lo); if (index || !num(t.target)) hi += .12 * (hi - lo);
    const at = x => Math.max(0, Math.min(100, 100 * (x - lo) / (hi - lo)));
    out.now = at(t.now); out.marks = lv.map(([k, x]) => ({ k, at: at(x), text: k + ' ' + px(x) })).sort((a, b) => a.at - b.at);
    return out;
  }
  // Labels under the bar: each as near its mark as the others allow. w: bar width in px; sizes are estimated, never measured.
  function spread(marks, left, right, w, ch) {
    const wide = s => s.length * ch + 14, lo = wide(left), hi = w - wide(right), out = marks.map(q => { const n = wide(q.text); return { n, x: q.at / 100 * w - n / 2 }; });
    let p = lo; for (const q of out) { q.x = Math.max(q.x, p); p = q.x + q.n; }
    p = hi; for (let i = out.length - 1; i >= 0; i--) { out[i].x = Math.min(out[i].x, p - out[i].n); p = out[i].x; }
    return out.map(q => Math.round(q.x + 7));
  }

  // ---- the page ------------------------------------------------------------------------------------------------------
  const HTML = `<div class="lc">
<p class="lc-sr" role="status" aria-live="polite"></p>
<div class="lc-head"><h2 class="lc-name"></h2><span class="lc-own"></span><span class="lc-fresh"><i aria-hidden="true"></i><span class="lc-freshw"></span></span></div>
<div class="lc-line"><b class="lc-leg"></b><span class="lc-lots"></span><span class="lc-near"></span><span class="lc-time"></span></div>
<div class="lc-body">
<div class="lc-score"><div class="lc-cap"><small>TOTAL SCORE</small><span class="lc-sum"><b class="lc-plus"></b><i>−</i><b class="lc-minus"></b><i>=</i></span></div>
<div class="lc-big"><b class="lc-total"></b><div class="lc-says"><span class="lc-word"></span><span class="lc-count"></span><span class="lc-note"></span></div></div>
<div class="lc-scale" aria-hidden="true"><s></s><s></s><u></u><div class="lc-at"><i></i></div></div><div class="lc-ends" aria-hidden="true"><span>−100 against</span><span>0</span><span>for +100</span></div></div>
<div class="lc-mid"><div class="lc-trail"></div><div class="lc-skips"><small class="lc-skhead"></small>${'<p><b></b><span></span></p>'.repeat(3)}</div></div>
<div class="lc-money"><div class="lc-cap"><small class="lc-mlabel"></small><span class="lc-mtag"></span></div><b class="lc-rs"></b><div class="lc-pct"><b class="lc-ma"></b><span class="lc-mb"></span></div><span class="lc-mc"></span><span class="lc-md"></span></div>
</div>
<div class="lc-low"><div class="lc-rail"><div class="lc-now"><b></b></div><div class="lc-bar" aria-hidden="true"><u></u><div class="lc-mk"><i></i></div><div class="lc-mk"><i></i></div><div class="lc-mk lc-mnow"><i></i></div></div>
<div class="lc-labels"><span class="lc-stop"></span><span class="lc-l"></span><span class="lc-l"></span><span class="lc-target"></span></div></div>
<div class="lc-waits">${'<p><b></b><em></em><span></span></p>'.repeat(2)}</div></div>
<div class="lc-foot"><span class="lc-receipt"></span><span class="lc-proof"></span></div>
</div>
<ul class="lc-tiles" aria-label="The nine answers behind the total">${NINE.map(() => '<li><span class="lt-name"></span><b></b><u aria-hidden="true"><i></i></u><small></small></li>').join('')}</ul>`;

  function mount(host, opt = {}) {
    host.innerHTML = HTML;
    const g = q => host.querySelector(q), all = q => [...host.querySelectorAll(q)];
    // Every write is skipped when nothing changed, so an unchanged publication costs no page layout.
    const put = (e, s) => { if (e._t !== s) { e._t = s; e.textContent = s; } }, cls = (e, s) => { if (e._c !== s) { e._c = s; e.className = s; } };
    const css = (e, k, s) => { const q = '_' + k; if (e[q] !== s) { e[q] = s; e.style[k] = s; } }, data = (e, k, s) => { const q = '_d' + k; if (e[q] !== s) { e[q] = s; e.dataset[k] = s; } }, tip = (e, s) => { if (e._h !== s) { e._h = s; e.title = s; } };
    const N = Object.fromEntries('sr name own fresh freshw leg lots near time plus minus total word count note at skhead mlabel mtag rs ma mb mc md stop target receipt proof'.split(' ').map(q => [q, g('.lc-' + q)]));
    const card = g('.lc'), fill = g('.lc-scale u'), skips = all('.lc-skips p').map(p => [...p.children]), waits = all('.lc-waits p').map(p => [p, ...p.children]);
    const nowMark = g('.lc-mnow'), marks = all('.lc-mk').slice(0, 2), labels = all('.lc-l'), nowText = g('.lc-now b'), done = g('.lc-bar u'), tiles = all('.lc-tiles li').map(li => [li, ...li.children]);
    const pen = root.ApexScoreTrail?.mount(g('.lc-trail'), opt); let wide = 1200, ch = 8.6, turn = 0, last = null, beat = 0, said = '', saidAt = -1e9;
    (opt.watch || (f => { const o = new root.ResizeObserver(q => f(q[0].contentRect.width)); o.observe(g('.lc-bar')); }))(w => { if (w > 0) { wide = w; ch = root.innerWidth >= 1700 ? 10.6 : 8.6; if (last) drawRail(last); } });
    const calm = opt.calm || (() => root.matchMedia('(prefers-reduced-motion: reduce)').matches);

    function drawRail(m) {
      const r = m.rail; if (!r) return;
      put(N.stop, r.left); put(N.target, r.right); put(nowText, r.nowText);
      const nw = nowText._t.length * (ch + 1.4), nx = r.now == null ? 0 : Math.max(0, Math.min(wide - nw, r.now / 100 * wide - nw / 2));
      css(nowText, 'transform', `translateX(${Math.round(nx)}px)`); css(nowMark, 'transform', `translateX(${(r.now ?? 0).toFixed(2)}%)`); css(nowMark, 'visibility', r.now == null ? 'hidden' : 'inherit');
      const paid = r.marks.find(q => q.k === 'PAID'), a = paid && r.now != null ? Math.min(paid.at, r.now) : 0, b = paid && r.now != null ? Math.max(paid.at, r.now) : 0;
      css(done, 'transform', `translateX(${a.toFixed(2)}%) scaleX(${((b - a) / 100).toFixed(4)})`); data(done, 'tone', paid && r.now >= paid.at ? 'for' : 'against');
      const xs = spread(r.marks, r.left, r.right, wide, ch);
      for (let i = 0; i < 2; i++) { const q = r.marks[i]; put(labels[i], q ? q.text : ''); css(marks[i], 'visibility', q ? 'inherit' : 'hidden'); if (q) { css(marks[i], 'transform', `translateX(${q.at.toFixed(2)}%)`); css(labels[i], 'transform', `translateX(${xs[i]}px)`); data(marks[i], 'k', q.k); } }
    }
    function draw(m, line, now = 0) {
      last = m;
      data(card, 'status', m.status); data(card, 'near', m.near); data(card, 'pane', m.pane); data(card, 'low', m.rail ? 'rail' : 'waits');
      put(N.name, m.name); tip(N.name, m.what); put(N.own, m.own); put(N.freshw, m.fresh); data(N.fresh, 'tone', m.freshTone);
      put(N.leg, m.leg); cls(N.leg, 'lc-leg' + (m.dashed ? ' off' : '') + (m.side ? ' ' + m.side.toLowerCase() : '')); put(N.lots, m.lots); put(N.time, m.time);
      put(N.near, m.near === 'stop' ? '⚠ NEAR STOP' : m.near === 'target' ? '◎ NEAR TARGET' : '');
      const f = line && !line.old && m.status === 'held' && Math.abs(line.step) >= (root.ApexScoreTrail?.CFG.flash ?? 5) && !calm();
      if (line && line.at !== beat) { beat = line.at; if (f) { turn ^= 1; N.total._f = ` f${turn} ${line.step > 0 ? 'up' : 'dn'}`; } else N.total._f = ''; }
      put(N.total, m.total); cls(N.total, 'lc-total t-' + m.tone + (m.hollow ? ' hollow' : '') + (m.total.length > 4 ? ' long' : '') + (m.status === 'held' ? N.total._f || '' : ''));
      put(N.plus, '▲ FOR ' + (m.plus ?? DASH)); put(N.minus, '▼ AGAINST ' + (m.minus ?? DASH));
      put(N.word, m.word); cls(N.word, 'lc-word w-' + m.wordTone); put(N.count, m.count); put(N.note, m.age || m.note); cls(N.note, 'lc-note' + (m.age ? ' warn' : ''));
      css(N.at, 'visibility', m.pct == null ? 'hidden' : 'inherit'); css(N.at, 'transform', `translateX(${(m.pct ?? 50).toFixed(1)}%)`);
      const d = (m.pct ?? 50) - 50; css(fill, 'transform', `scaleX(${(d / 50).toFixed(3)})`); data(fill, 'tone', m.tone);
      pen?.draw(m.pane === 'line' ? line : null, m.final);
      put(N.skhead, m.skips.count ? 'SIGNALS NOT TAKEN TODAY · ' + m.skips.count : 'SIGNALS NOT TAKEN TODAY'); skips.forEach(([a, b], i) => { const k = m.skips.rows[i]; put(a, k ? k.head : i ? '' : 'None'); put(b, k ? k.why : ''); tip(b, k ? k.why : ''); });
      const M = m.money; put(N.mlabel, M.label); put(N.mtag, M.tag); put(N.rs, M.text); cls(N.rs, 'lc-rs t-' + M.tone + (M.hollow ? ' hollow' : '')); put(N.ma, M.a); cls(N.ma, 'lc-ma t-' + M.aTone); put(N.mb, M.b); put(N.mc, M.c); put(N.md, M.d || '');
      drawRail(m);
      waits.forEach(([p, a, e, b], i) => { const w = m.waits[i]; put(a, w ? w.name : ''); put(e, w ? w.side : ''); cls(e, w ? w.side.toLowerCase() : ''); put(b, w ? w.text : i || m.rail ? '' : 'Waiting for the two live books'); cls(p, w ? w.used ? 'used' : w.points != null && w.points <= 10 ? 'close' : '' : 'none'); });
      put(N.receipt, m.foot); tip(N.receipt, m.footMore); put(N.proof, m.proof);
      m.tiles.forEach((q, i) => { const [li, n, b, , sm] = tiles[i], bar = tiles[i][3].firstElementChild; cls(li, 'k-' + q.tone + (q.hollow ? ' hollow' : '')); put(n, q.name); put(b, q.text); put(sm, q.sub); css(bar, 'transform', `scaleX(${q.bar.toFixed(3)})`); });
      if (m.say !== said && (now - saidAt >= LIM.say || m.status !== draw.was)) { said = m.say; saidAt = now; draw.was = m.status; put(N.sr, m.say); }
    }
    return { draw };
  }

  // ---- what is remembered: the last score of this purchase, for a pause, a reload and the sale -------------------------
  function memory(opt = {}) {
    const store = opt.store === undefined ? (() => { try { return root.localStorage; } catch { return null; } })() : opt.store;
    let kept = null, saved = -1e9;
    const good = (j, key) => !!j && j.key === key && !!j.v && num(j.v.total) && Math.abs(j.v.total) <= 100 && num(j.v.at) && Array.isArray(j.v.rows) && j.v.rows.length <= 12 && j.v.rows.every(r => r && typeof r.id === 'string' && (r.points == null || num(r.points) && Math.abs(r.points) <= 100));
    return {
      keep(key, v, now) {
        kept = { key, v: { total: v.total, shown: v.shown, tone: v.tone, answered: v.answered, possible: v.possible, at: v.at, rows: (v.rows || []).map(r => ({ id: r.id, name: r.name, points: r.points, state: r.state })) } };
        if (now - saved >= LIM.save) { saved = now; this.save(); }
      },
      save() { if (!kept || !store) return; try { store.setItem(STORE, JSON.stringify(kept)); } catch { /* full or private: memory only */ } },
      get(key) {
        if (kept?.key === key) return kept.v;
        try { const j = JSON.parse(store.getItem(STORE) || 'null'); if (good(j, key)) { kept = { key, v: j.v }; return j.v; } } catch { /* damaged: dropped */ }
        return null;
      }
    };
  }

  // One controller: takes both views, feeds the line, keeps the last score, gives the drawing.
  function control(opt = {}) {
    const clock1 = opt.clock || (() => root.performance.now() / 1000), wall = opt.wall || (() => Date.now() / 1000);
    const mem = memory(opt), trail = root.ApexScoreTrail?.create({ store: opt.store, clock: clock1 });
    const seen = { v: { at: null, base: 0, got: 0 }, t: { o: null, base: 0, got: 0 } }; let points = { key: '', by: {} };
    // The age as given, or the time since this very reading first came, whichever is longer. A frozen view cannot look fresh.
    const ageOf = (s, o, id) => { if (!o) return null; const now = clock1(), a = num(o.ageMs) ? o.ageMs / 1000 : 0; if (id == null || s.at !== id) { s.at = id; s.base = a; s.got = now; } return Math.max(a, s.base + now - s.got); };
    function step(v, t) {
      const now = clock1(), vAge = ageOf(seen.v, v, v?.at ?? null), tAge = ageOf(seen.t, t, t ? t.at ?? [t.now, t.netRs, t.heldS, t.status].join('|') : null);
      const st = t ? t.status : v?.held ? 'held' : 'flat', live = st === 'held', past = (st === 'sold' || st === 'closed') && !!t?.src, own = live || past ? keyOf(t || v) : null;
      const at = secs(v?.at), mine = live && !!v && v.held && (!t || same(v, t));
      if (mine && num(v.total) && num(at)) {
        mem.keep(own, { ...v, at }, now);
        const tin = bought(t || v, at), by = Object.fromEntries((v.rows || []).map(r => [r.id, r]));
        if (trail && num(tin) && state(v.state) === 'live') trail.push({ key: own, tin: Math.min(tin, at), at, total: v.total, n: v.answered, of: v.possible, whole: [...HELD_ONLY].every(id => num(by[id]?.points)) });
      }
      const where = own || leg(v) + '|' + (v?.key ?? ''); if (points.key !== where) points = { key: where, by: {} };
      if (v && (mine || !live && !past)) for (const r of v.rows || []) if (num(r.points) && state(r.state) === 'live') points.by[r.id] = { p: r.points, at: now - (num(r.ageMs) ? r.ageMs / 1000 : 0) };
      if (own) trail?.load(own);
      // Ages of the stored points and of the trade are counted on this clock; times of day come from the publication or the laptop.
      const m = model(v, t, { vAge, tAge, kept: own ? mem.get(own) : null, points: points.by, names: root.ApexBooks, now });
      if (m.money.hollow) m.money.tag = 'OLD ' + clock(num(secs(t.at)) ? secs(t.at) : wall() - tAge);
      return { m, line: own && trail ? trail.view(own) : null, now };
    }
    return { step, save() { trail?.save(); mem.save(); } };
  }

  function start() {
    const host = root.document.getElementById('liveCard'); if (!host || host._live) return;
    host._live = true;
    const ctl = control(), ui = mount(host); let queued = false;
    const view = q => { try { return q?.view?.() || null; } catch { return null; } };
    const doc = root.document;
    let ready = null;
    const paint = () => { queued = false; if (!ready || doc.hidden) return; const q = ready; ready = null; ui.draw(q.m, q.line, q.now); };
    // Taken in at every publication, also in a hidden tab, so the line has no hole. Drawn once a frame, only when seen.
    const take = () => { ready = ctl.step(view(root.ApexInsights), view(root.ApexTrade)); if (!queued && !doc.hidden) { queued = true; root.requestAnimationFrame(paint); } };
    doc.addEventListener('apex:view', take); doc.addEventListener('apex:trade', take);
    doc.addEventListener('visibilitychange', () => { queued = false; if (doc.hidden) ctl.save(); else take(); });
    root.addEventListener('pagehide', ctl.save);
    root.setInterval(take, 1000);      // ages count on when nothing arrives
    take();
  }
  root.ApexLiveCard = Object.freeze({ LIM, NINE, model, parts, rail, spread, control, mount, start });
  if (root.document) { if (root.document.readyState === 'loading') root.document.addEventListener('DOMContentLoaded', start); else start(); }
})(typeof window !== 'undefined' ? window : globalThis);
