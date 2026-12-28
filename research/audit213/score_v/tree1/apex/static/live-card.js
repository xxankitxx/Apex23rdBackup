// The live card (#liveCard), its nine tiles (#liveTiles) and three small cards (#liveSmall). DISPLAY ONLY: it draws what ApexInsights.view() and ApexTrade.view() give.
// It computes no score and no rule. Four promises:
//   1. The same boxes, in the same places and heights, in every state. Nothing is hidden, added or rebuilt.
//   2. An old value stays, dated. After 60 s it turns hollow, says OLD and the time, and no word stands beside it.
//      One reading of the nine that is waiting is a normal state: neutral, with its last answer and that answer's age.
//   3. A score is shown only for the option and the purchase it was made for. Otherwise the place says WAITING.
//   4. FOR minus AGAINST is printed only when the tiles really add up to the total.
(function (root) {
  'use strict';
  const LIM = Object.freeze({ tag: 3, old: 60, say: 10, save: 5, bids: 6 });        // seconds. bids: on a healthy page the bids carry exchange stamps 3 to 5 s old
  const KEEP_SOLD = true;      // after a sale the card stays with the last trade until the next signal; false: only as long as the trade view says 'sold'
  const STORE = 'apex.liveCard.v1', DASH = '–';
  // Fallback names, only until the score's own names arrive. Same nine, same order as the score's list.
  const NINE = [['evidence', 'Market evidence'], ['forecast', 'Option forecast'], ['conditions', 'Market push'], ['sidenow', 'Day direction'], ['books', 'Other books'],
    ['sidewatch', 'Option chart'], ['premium', 'Option holding up'], ['desks', 'Past patterns'], ['lab', 'Next 2 minutes']];
  const HELD_ONLY = new Set(['conditions', 'books', 'desks']);
  const LOW = 3;      // points: a reading of one to three stands on a pale tile, so that a −1 is not painted like a −14

  const num = x => typeof x === 'number' && Number.isFinite(x), txt = x => typeof x === 'string' ? x.trim() : '';
  const inr = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 }), inr1 = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 1 }), two = n => (n < 10 ? '0' : '') + n;
  const sg = v => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v);
  const rs = v => { const r = Math.round(v); return (r > 0 ? '+₹' : r < 0 ? '−₹' : '₹') + inr.format(Math.abs(r)); };
  const px = v => num(v) ? (Math.abs(v) >= 2000 ? inr1.format(v) : v.toFixed(2)) : DASH;
  const isoDay = at => new Date((at + 19800) * 1000).toISOString().slice(0, 10), sod = s => { const q = /^(\d\d):(\d\d):(\d\d)/.exec(txt(s)); return q ? q[1] * 3600 + q[2] * 60 + +q[3] : NaN; };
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

  // Enough answers for a word, by the score's own least number. Not the view's `thin`: that says that three or fewer readings take a side,
  // however many answered, and such a total is a real one.
  const enough = v => num(v?.answered) && v.answered >= (root.ApexEvidence?.CALL?.min ?? 3);
  const like = (a, b) => a == null || b == null || a === '' || b === '' || typeof a !== typeof b ? true : num(a) ? Math.abs(secs(a) - secs(b)) < 5 : a === b;
  const iso = e => (/^\d{4}-\d\d-\d\d/.exec(txt(e)) || [''])[0];
  // The score and the trade speak of the same option and the same purchase.
  const same = (v, t) => !!v && !!t && leg(v) !== '' && leg(v) === leg(t) && like(iso(v.expiry), iso(t.expiry)) && like(v.fill, t.fill);
  const keyOf = t => [leg(t), iso(t.expiry), num(t.fill) ? Math.round(secs(t.fill)) : t.fill ?? ''].join('|');
  // The view of a sold trade has no contract details any more: today's last trade, filled up with what the card saw while it was held.
  function last(t, was) {
    const r = t?.receipt; if (!r || t.status === 'held' || t.status === 'pending' || t.status === 'flat' && !KEEP_SOLD) return t;
    const src = t.src || r.src, o = leg(t) ? t : r; if (!src || !leg(o)) return t;
    const w1 = was && was.src === src && leg(was) === leg(o) && (!r.in || !num(secs(was.fill)) || clock(secs(was.fill)) === txt(r.in)) ? was : {};
    if (t.status === 'flat' && w1 !== was) return t;       // this browser saw nothing of it: the next candidate is worth more than an empty card
    return { ...t, status: t.status === 'closed' ? 'closed' : 'sold', src, name: t.name || r.name, strike: o.strike, side: o.side, netRs: t.netRs ?? r.rs, netPct: t.netPct ?? r.pct, lots: t.lots ?? w1.lots, expiry: t.expiry ?? w1.expiry, fill: t.fill ?? w1.fill, bestRs: t.bestRs ?? r.bestRs ?? w1.bestRs, tradeBackRs: t.tradeBackRs ?? r.backRs ?? null };
  }
  const bought = (t, at) => { const f = secs(t.fill); return num(f) && f > 1e9 ? f : num(t.heldS) && num(at) ? at - t.heldS : null; };

  // The rows whose points make the printed total: all that carry points, or only those answering now. No match: null.
  function parts(rows, shown) {
    const T = parse(shown); if (T == null) return null;
    for (const pick of [rows.filter(r => num(r.points) && r.counted !== false), rows.filter(r => num(r.points) && state(r.state) === 'live')]) {
      if (!pick.length) continue;
      const sum = pick.reduce((s, r) => s + r.points, 0);
      if (Math.abs(sum - T) < (Number.isInteger(T) ? 1e-6 : 1)) return { ids: new Set(pick.map(r => r.id)), plus: pick.reduce((s, r) => s + Math.max(0, r.points), 0), minus: -pick.reduce((s, r) => s + Math.min(0, r.points), 0) };
    }
    return null;
  }

  // v: the score's view or null. t: the trade's view or null. c: {vAge, tAge, kept, points, names, now}, ages in seconds.
  // kept: the last score of THIS purchase. points: the last points each reading gave for this option.
  function model(v, t, c) {
    const st = t ? t.status : v?.held ? 'held' : 'flat', selling = st === 'held' && /^selling/.test(txt(t?.why)), names = c.names || {}, name = q => txt(names.name?.(q)) || txt(q), short = q => txt(names.short?.(q)) || name(q);
    const held = st === 'held', done = st === 'sold' || st === 'closed' && !!t?.src && !!leg(t), wait = st === 'pending', shut = st === 'closed';
    // Nothing has arrived yet (the page just opened, or its first publication was refused as too old): whether a trade is open is not known.
    const blank = !v?.held && v?.at == null && (!t || t.at == null && t.state === 'waiting'), m = { status: done && !shut ? 'sold' : st };
    // Before the open, and after it until the first total of the day with enough answers (c.first, kept by control), there is no option and no
    // total to read: one answer of six, another option every few seconds, an old total of before the open. Option, total and tiles wait together.
    const pre = st === 'flat' && !blank && /not open yet/.test(txt(t?.why)), early = pre || st === 'flat' && !blank && c.first === false, v0 = v; if (early) v = null;
    // ---- whose trade
    m.own = selling ? '● SELLING, WAITING FOR A PRICE' : held ? '● HOLDING' : wait ? '◔ SIGNAL, NOT BOUGHT YET' : shut ? '■ MARKET CLOSED' : done ? '■ SOLD' : blank ? '○ NOT KNOWN YET' : '○ NOT BOUGHT';
    m.name = t?.src && (held || wait || done) ? txt(t.name) || name(t.src) : held ? 'Trade open' : shut ? 'Market closed' : blank ? 'Waiting for data' : pre ? 'Market not open yet' : 'No trade open';
    m.what = t?.src && (held || wait || done) ? txt(names.what?.(t.src)) : '';
    const o = held && !t ? v : held || wait || done ? t : v;
    m.leg = leg(o) || (shut ? 'No option' : 'No option yet'); m.side = side(o?.side); m.dashed = !(held || done);
    m.lots = held || wait || done ? [num(t?.lots) ? t.lots + (t.lots === 1 ? ' lot' : ' lots') : '', o?.expiry ? 'expires ' + (iso(o.expiry) === c.day ? 'TODAY' : day(o.expiry)) : ''].filter(Boolean).join(' · ') :
      leg(o) ? 'best score now' : shut || pre ? '' : 'waiting for the first answers';
    m.time = held ? [num(t?.heldS) ? 'Held ' + span(t.heldS) : '', selling || !num(t?.leavesInS) ? '' : t.leavesInS >= 1 ? 'leaves in ' + span(t.leavesInS) : 'leaves now'].filter(Boolean).join(' · ') :
      done ? t.receipt?.in && t.receipt?.at ? `Bought ${txt(t.receipt.in).slice(0, 5)} · sold ${txt(t.receipt.at).slice(0, 5)}` : num(t.heldS) ? 'Was held ' + span(t.heldS) : '' : shut ? '' : txt(t?.buysFrom) ? 'Buys from ' + txt(t.buysFrom) : t?.buysOpen === false ? 'Not buying now' : txt(t?.buysUntil) ? 'Buys until ' + txt(t.buysUntil) : '';
    m.near = held && t?.near === 'stop' ? locked(t) ? 'lock' : 'stop' : held && t?.near === 'target' ? 'target' : '';
    // What happens there, and at which price. A Nifty level is named as one: the option's price at it is only an estimate.
    const exit = !m.near ? '' : m.near === 'target' ? num(t.target) ? (onNifty(t) ? 'NIFTY ' : '') + px(t.target) : num(t.targetNifty) ? 'NIFTY ' + px(t.targetNifty) : '' : !num(t.stop) ? '' : onNifty(t) ? 'NIFTY ' + px(t.stop) : t.stopEst && num(t.stopNifty) ? 'NIFTY ' + px(t.stopNifty) : px(t.stop);
    m.nearText = !m.near ? '' : { stop: '⚠ NEAR STOP', lock: '◆ PROFIT LOCKED', target: '◎ NEAR TARGET' }[m.near] + (exit ? ' · SELLS AT ' + exit : '');

    // ---- the score: this option's own, or the last one of this purchase, or nothing
    let s = null, sAge = null, dated = false;
    const mine = !v ? false : held ? !t ? !!v.held : !!v.held && same(v, t) : wait ? !v.held && same({ ...v, fill: null }, { ...t, fill: null }) : !done && !shut && !v.held;
    if (mine && num(v.total)) { s = v; sAge = num(c.vAge) ? c.vAge : 0; }
    else if ((held || done) && c.kept) { s = c.kept; dated = true; }
    const vs = pre || !v0 ? 'waiting' : state(v0.state), hard = !!s && !done && (dated || sAge > LIM.old || vs === 'old' || vs === 'failed'), paused = !!s && !done && !hard && vs === 'paused';
    const aged = !!s && !done && !hard && sAge >= LIM.tag;
    m.total = s ? txt(s.shown) || sg(Math.round(s.total) + 0) : DASH; m.num = s ? s.total : null;
    m.tone = s && !done && ['for', 'split', 'against'].includes(s.tone) ? s.tone : 'none';      // 'none' from the score: old, or too few answers. After the sale the colour belongs to the result
    m.hollow = hard; const icon = { for: '▲ ', split: '◆ ', against: '▼ ', none: '' }[m.tone], when = s ? clock(secs(s.at)) : '';
    // `word` is the score's own word and nothing else; `alt` stands in its place when there is none.
    m.word = s && !done && !hard && !selling ? txt(s.word) : ''; m.selling = selling; m.icon = m.word ? icon : '';
    m.alt = m.word ? '' : selling ? 'BEING SOLD' : !s ? done ? 'NOT KEPT' : shut ? 'CLOSED' : 'WAITING' : done ? sod(t?.receipt?.at) - sod(when) > 10 ? 'LAST SEEN ' + when.slice(0, 5) : 'AT THE SALE' : hard ? 'OLD ' + when : paused ? 'PAUSED ' + when : 'NO WORD YET';
    // What the big number is: the score's view as it stands now, an earlier total (this trade's own, or at the sale), or none.
    m.mirror = !done && !dated && (!!s || mine && !!v); m.shows = m.mirror ? 'now' : s ? 'before' : 'none';
    m.waiting = pre ? 'open' : early ? 'answers' : '';
    m.wordTone = !s ? 'none' : done ? 'done' : hard || paused ? 'old' : m.tone;
    m.count = blank ? '' : s && num(s.answered) && num(s.possible) ? `${s.answered} of ${s.possible} answered` : mine && num(v.answered) && num(v.possible) ? `${v.answered} of ${v.possible} answered` : early && vs === 'live' && !v0.held && num(v0.answered) && num(v0.possible) ? `${v0.answered} of ${v0.possible} answered` : '';
    m.countTip = s && s.thin && enough(s) ? 'Three or fewer of them take a side.' : '';
    m.age = aged ? (paused ? 'paused · ' : '') + ago(sAge) + ' old' : ''; m.note = s && !done && !hard && !aged ? txt(s.note) : '';
    m.totalTip = 'From −100, all against, to +100, all for. It buys nothing and sells nothing.' + (s && s === v && num(v.lo) && num(v.hi) && Math.round(v.hi) > Math.round(v.lo) ? ` The answers still missing can move it to between ${sg(Math.round(v.lo) + 0) || 0} and ${sg(Math.round(v.hi) + 0) || 0}.` : '');
    m.pct = s ? Math.max(0, Math.min(100, (s.total + 100) / 2)) : null;

    // ---- nine tiles
    const src = s || (mine ? v : null), list = Array.isArray(src?.rows) ? src.rows : [], add = s ? parts(list, m.total) : null, share = add ? Math.max(1, 100 / Math.max(1, add.ids.size)) : 12;
    m.plus = add ? add.plus : null; m.minus = add ? add.minus : null;
    m.tiles = NINE.map(([id, plain], i) => {
      const r = list.find(q => q?.id === id) || (list[i] && !NINE.some(n => n[0] === list[i].id) ? list[i] : null), was = c.points?.[id], rs1 = r ? state(r.state) : 'waiting';
      const out = { name: txt(r?.name) || plain, text: DASH, tone: 'none', sub: '', bar: 0, hollow: false, wait: false, low: false };
      const put = (p, hollow) => { p = Math.round(p) + 0; out.text = (p > 0 ? '▲ ' : p < 0 ? '▼ ' : '● ') + (sg(p) || '0'); out.tone = p > 0 ? 'for' : p < 0 ? 'against' : 'even'; out.bar = Math.max(-1, Math.min(1, p / share)); out.hollow = hollow; out.low = p !== 0 && Math.abs(p) <= LOW; };
      const inTotal = r && num(r.points) && (add ? add.ids.has(r.id) : r.counted !== false), age1 = num(r?.ageMs) ? r.ageMs / 1000 : null;
      if (inTotal) { put(r.points, hard); if (!done && !hard && (rs1 === 'old' || rs1 === 'paused') && age1 != null) out.sub = ago(age1) + ' old'; }
      else if (!done && rs1 !== 'none' && (r && num(r.points) || was && s)) {      // its last answer, not in the total: neutral, no share of the bar
        const own = r && num(r.points), a2 = own ? age1 : Math.max(0, c.now - was.at);
        put(own ? r.points : was.p, hard); out.wait = !hard; out.bar = 0; out.sub = 'waiting' + (a2 >= 1 ? ' · ' + ago(a2) : '');
      } else out.sub = shut && !done ? '' : !held && !done && !blank && HELD_ONLY.has(id) ? 'after the buy' : done ? s ? 'no answer' : '' : rs1 === 'none' ? 'not now' : rs1 === 'failed' ? 'not working' : '';      // no answer yet, or no total kept: the dash. It is said once, under the word of the total
      if (!inTotal && !hard && !done && num(r?.waitS)) out.sub = 'ready in ' + Math.max(1, Math.round(r.waitS)) + ' s';
      out.say = (out.wait ? 'Its last answer. It does not count until it answers again. ' : '') + txt(r?.say);
      return out;
    });

    // ---- the money
    const ts = !t ? 'waiting' : state(t.state), tAge = num(c.tAge) ? c.tAge : null, tHard = !!t && held && (ts === 'old' || tAge > LIM.old), tGone = held && !!t && tAge == null, tTag = held && !tHard && tAge >= LIM.tag ? ago(tAge) + ' old' : '';
    const M = m.money = { label: '', text: DASH, tone: 'none', hollow: tHard, tag: tHard ? 'OLD ' + clock(c.now - tAge) : tGone ? 'age unknown' : tTag, a: '', b: '', c: '', aTone: '' };
    const show = v1 => { if (num(v1)) { M.text = rs(v1); M.tone = Math.round(v1) > 0 ? 'for' : Math.round(v1) < 0 ? 'against' : 'even'; } };
    // The bids come about once a second, the price more often: never more than the price now would leave after the charge of selling.
    const net = held && mine && num(v.sale?.net) ? num(t?.netRs) ? Math.min(v.sale.net, t.netRs - (num(v.cost?.sell) ? v.cost.sell : 0)) : v.sale.net : null;
    if (held) {
      M.label = 'RESULT NOW'; M.tip = 'After the charge of buying. The charge of selling comes on top: the line “If sold now” has both.'; show(t?.netRs);
      M.a = num(t?.netPct) ? sg(+t.netPct.toFixed(1)) + ' %' : ''; M.aTone = tHard ? 'none' : M.tone; M.b = best(t);
      const q = mine ? v.sale : null, k = mine ? v.cost : null;
      M.c = net != null ? `If sold now, after charges ${q.est || q['+est'] ? 'about ' : ''}${rs(net)}${num(q.units) && num(q.of) && q.units < q.of ? ` · bids for ${inr.format(q.units)} of ${inr.format(q.of)}` : ''}` : q && num(q.units) && num(q.of) && q.units >= q.of ? 'If sold now: not known yet' : q && num(q.units) && num(q.of) ? `Bids seen take only ${inr.format(q.units)} of ${inr.format(q.of)}` : 'If sold now: waiting for bids';
      // One stop of the data, one age in this box: the price's, beside RESULT NOW. The bids say their own only beside a fresh price, or when they are much older than it,
      // and only from 6 s: at 3 s the words came and went every second.
      if (q && num(q.ageMs) && q.ageMs >= 1000 * LIM.bids && !(tTag && q.ageMs / 1000 - tAge < LIM.say)) M.c += ' · ' + ago(q.ageMs / 1000) + ' old';
      M.d = (num(k?.even) ? `Break-even ${k.est ? 'about ' : ''}${paisaUp(k.even)} · charges ` : 'Charges in and out ') + (num(k?.rs) ? '₹' + inr.format(Math.round(Math.abs(k.rs))) : 'not known yet');
    } else if (done && shut && num(t.today?.rs)) {      // after the close the day is the figure; the last trade stands under it and in the list
      M.label = 'TODAY AFTER CHARGES'; show(t.today.rs); M.b = won(t); M.c = num(t.netRs) ? 'Last trade ' + rs(t.netRs) : ''; M.d = dayBack(t);
    } else if (done) {
      M.label = 'RESULT AFTER CHARGES'; show(t.netRs); M.a = num(t.netPct) ? sg(+t.netPct.toFixed(1)) + ' %' : ''; M.aTone = M.tone; M.b = best(t);
      M.c = today(t); M.d = dayBack(t);
    } else {
      M.label = 'TODAY AFTER CHARGES'; show(t?.today?.rs); M.a = ''; M.b = won(t); const io = !wait && !blank && mine && vs === 'live' && num(v.cost?.inOut) && v.cost.inOut > 0 ? v.cost : null;
      M.c = wait ? 'No money in this yet' : io ? 'Buying and selling now costs about ₹' + inr.format(Math.round(io.inOut)) : blank ? '' : 'No money in a trade'; M.d = dayBack(t);
    }
    // ---- stop, paid, now, target; without a trade, how near the two live books are
    const net3 = net != null && num(v.sale.ageMs) && v.sale.ageMs <= 1000 * LIM.tag ? net : null, evenAt = held && mine && num(v.cost?.even) ? v.cost.even : null;      // older than 3 s is 'old' everywhere on the page
    if (M.tone === 'for' && (net3 != null ? Math.round(net3) <= 0 : evenAt != null && num(t?.now) && t.now < evenAt)) { M.tone = 'even'; if (M.aTone === 'for') M.aTone = 'even'; }      // green only when a sale now would leave money
    m.rail = held ? rail(t, mine ? v.cost?.even : null, net3, c.stopRs) : null;
    const k0 = held && mine ? v.cost : null;
    const paidBy = {sweep: 'PAID: the order book’s prices for the whole quantity.', touch: 'PAID is an estimate: the best offer at the purchase. The full quantity may cost more.', ltp: 'PAID is an estimate: the last traded price. No buy quote was available.'};
    m.paidTip = !k0 || typeof k0.est !== 'boolean' ? '' : paidBy[k0.basis] || (k0.est ? 'PAID is an estimate: not the order book’s prices for the whole quantity.' : 'PAID: the order book’s prices for the whole quantity.');
    m.waits = held || shut ? [] : (Array.isArray(t?.waits) ? t.waits : []).slice(0, 2).map(w => ({ w, spent: w.used === true || /^done/i.test(txt(w.state)) })).map(({ w, spent }) => ({ name: txt(names.name?.(w.src)) || txt(w.name) || name(w.src), side: side(w.side), used: spent || txt(w.state) === 'not running',
      text: spent ? 'done for today' : num(w.points) ? away(w.points, w.src) + (side(w.used) ? ` · ${side(w.used)} side done` : '') : wait ? (w.src === t.src ? 'signal now' : 'waits its turn') : txt(w.text) || (w.used ? 'done for today' : t?.buysOpen === false ? 'not buying now' : DASH), points: num(w.points) && !spent ? Math.abs(w.points) : null }));
    const list2 = Array.isArray(t?.skipped) ? t.skipped : [];
    m.skips = { none: blank ? DASH : 'None', count: num(t?.skippedN) ? t.skippedN : list2.length, rows: !list2.length && txt(t?.why) && t.buysOpen === false ? [{ head: 'Not buying now', why: txt(t.why) }] : list2.slice(0, 2).map(k => ({ head: [typeof k.at === 'number' ? clock(secs(k.at)).slice(0, 5) : txt(k.at).slice(0, 5), short(k.src), leg(k) || side(k.side)].filter(Boolean).join(' '), why: txt(k.why) })) };
    m.pane = held || done ? 'line' : 'skips'; m.final = done;
    const o2 = !held && !done && !shut && c.other && (!wait || c.other.of === m.leg) ? c.other : null, o3 = o2 && o2.age >= LIM.tag;
    m.other = o2 && !early ? { leg: leg(o2), text: (o3 ? '' : { for: '▲ ', split: '◆ ', against: '▼ ' }[o2.tone] || '') + txt(o2.shown), more: o3 ? ago(o2.age) + ' old' : txt(o2.word), tone: o3 ? 'none' : o2.tone } : { leg: '', text: DASH, more: shut || early ? '' : 'waiting', tone: 'none' };
    m.foot = t?.receipt && done ? txt(t.receipt.text) : ''; m.footMore = t?.receipt && done ? txt(t.receipt.detail) : '';
    m.small = small(pre ? null : v0, t, held, done, shut, m.leg, blank, c.vAge);      // the levels and the market stay while the total waits
    m.proof = held || done ? 'Not proven · sells nothing' : 'Not proven · buys nothing';
    // ---- the header light: the worse of the two
    const bad = tHard || hard || pre && tAge > LIM.old, pause = held && (ts === 'paused' || paused) || !held && vs === 'paused' && !done && !shut;
    m.fresh = shut || done ? 'Final' : bad ? 'OLD' : pause && !early ? 'PAUSED' : blank || early && !pre && vs !== 'live' ? 'WAITING' : tGone ? 'AGE UNKNOWN' : aged || tTag ? ago(Math.max(aged ? sAge : 0, tTag ? tAge : 0)) + ' old' : 'Live';
    m.freshTone = shut || done ? 'done' : m.fresh === 'Live' ? 'live' : 'old';
    // ---- said aloud only when one of these words changes, never with the figures
    m.say = [m.own.slice(2).toLowerCase(), m.name, held || wait || done ? m.leg : '', s && !hard && !paused && !done && !selling && txt(s.word) ? txt(s.word).toLowerCase() : hard ? 'score is old' : paused ? 'score is paused' : '', m.near ? 'near the ' + (m.near === 'lock' ? 'profit lock' : m.near) : ''].filter(Boolean).join(', ');
    return m;
  }
  // Zero points: the Pullback is then inside its buying zone (not yet a signal), the Opening range at its price.
  const away = (p, src) => { p = Math.abs(Math.round(p)); return p ? p + (p === 1 ? ' point away' : ' points away') : src === 'apex_edge' ? 'in its buying zone' : 'at its level now'; };
  // Three small cards: the day (or the last trade), the room to the next levels of the Nifty futures, stocks and orders.
  // The levels are futures prices, some 30 points from the Nifty in the header, so the card says which price they are measured from.
  function small(v, t, held, done, over, on, blank, vAge) {
    const lv = v?.levels || v?.['+levels'], gap = q => num(lv.price) ? Math.abs(Math.round(q.at) - Math.round(lv.price)) : Math.round(q.away), to = (q, way) => q && num(q.away) && num(q.at) ? `${way} ${gap(q) ? gap(q) + ' to' : 'at'} ${inr.format(q.at)}` : '';
    const room = [to(lv?.above, '▲'), to(lv?.below, '▼')].filter(Boolean).join(' · '), age = num(lv?.ageMs) && lv.ageMs >= 1000 * LIM.say && !over ? ' · ' + ago(lv.ageMs / 1000) + ' old' : '';
    const day1 = num(t?.today?.rs) ? rs(t.today.rs) : DASH, r = t?.receipt, sign = x => !num(x) ? '' : Math.round(x) > 0 ? 'for' : Math.round(x) < 0 ? 'against' : '';
    const cand = v && !v.held && leg(v) && state(v.state) === 'live', next = cand && num(v.total) && enough(v);
    // Above 40 characters the orders stand under the line about the stocks; above 60 (some are missing) it needs both rows and they wait under the pointer.
    const stock = over ? '' : txt(v?.stocks?.line), orders = over ? '' : txt(v?.queue?.line), long = stock.length > 40, two = stock.length > 60;
    const sAge = num(v?.stocks?.ageMs) ? v.stocks.ageMs / 1000 : vAge, stale = stock && !/^(Waiting|Cash market closed)/.test(stock) && num(sAge) && sAge >= LIM.say ? ' · ' + ago(sAge) + ' old' : '';   // its own age when the score gives it, else the score's
    return [done && !over ? { label: 'BEST SCORE NOW, NOT BOUGHT', text: next ? `${txt(v.shown)} ${leg(v)}` : cand ? leg(v) : 'Waiting', more: next ? txt(v.word) : cand ? 'waiting for answers' : '', tone: '', tip: '' } :
      !held ? { label: 'LAST TRADE', text: r && num(r.rs) ? rs(r.rs) : blank ? 'Waiting' : 'None yet today', more: r ? leg(r) : '', tone: sign(r?.rs), tip: r ? txt(r.text) + ' · ' + txt(r.detail) : '' } : { label: 'BOOKED TODAY' + dayBack(t).replace('Day best', ' · BEST'), text: day1, more: won(t), tone: sign(t?.today?.rs), tip: dayBack(t) ? `Closed trades only, after charges. The best total was at ${txt(t.dayBestAt).slice(0, 5)}. The trade held now is not in it.` : '' },
      { label: 'FUTURES LEVELS' + (num(lv?.price) && !over ? ' · NOW ' + inr.format(Math.round(lv.price)) : ''), text: over ? 'Market reading ended' : room || (lv ? 'No level near' : 'Waiting for the levels'), more: over ? '' : age.slice(3), tone: '', tip: txt(lv?.line) },
      { label: 'MARKET' + (v?.stocks?.line && !over && leg(v) && leg(v) !== on ? ' FOR ' + leg(v) : '') + stale, text: over ? 'Market reading ended' : stock || 'Waiting for the stocks', more: two ? '' : orders + (!stale && num(vAge) && vAge >= LIM.say && orders && !/^Waiting/.test(orders) ? ' · ' + ago(vAge) + ' old' : ''), long, tone: '', tip: [stock, two && orders].filter(Boolean).join(' · ') }];
  }
  // Doc 195: two facts, two places. This trade gave back so much of its own best; the day gave back so much of its best closed total.
  // Nobody can give back more than the best: from there on it is ALL, and the big figure shows the loss.
  // Shapes, not words: at 1280 and 1366 wide a longer line would be cut off.
  const fell = (back, top) => Math.round(back) >= Math.round(top) ? 'ALL' : rs(back).replace('+', '');
  const best = t => !num(t?.bestRs) ? '' : 'best ' + rs(t.bestRs) + (num(t.tradeBackRs) && Math.round(t.tradeBackRs) > 0 ? ` ▼ ${fell(t.tradeBackRs, t.bestRs)}` : '');
  const dayBack = t => num(t?.dayBestRs) && num(t.dayBackRs) && Math.round(t.dayBackRs) > 0 ? `Day best ${rs(t.dayBestRs)} ▼ ${fell(t.dayBackRs, t.dayBestRs)}` : '';
  const won = t => num(t?.today?.won) && num(t?.today?.lost) ? `${t.today.won} won · ${t.today.lost} lost` : '';
  const today = t => num(t?.today?.rs) ? `Today ${rs(t.today.rs)}${won(t) ? ' · ' + won(t) : ''}` : '';

  // The stop stands at or above the price paid: a sale there is a gain (or nothing lost).
  const paisaUp = x => (Math.ceil(x * 100 - 1e-6) / 100).toFixed(2);      // rounded up: never a price that still loses
  const onNifty = t => num(t.stop) && num(t.now) && t.stop > 5 * t.now && t.stop > 5000;      // an option that lost most of its price keeps its own stop
  const locked = t => num(t?.stop) && num(t.paid) && num(t.now) && t.stop >= t.paid && !onNifty(t);
  // What a sale at the stop would leave: the result now, moved to the stop's price, less the charge of selling as the line “If sold now” has it.
  // That charge goes with the price (all but some ₹24 of it), so it is taken in proportion. To ten rupees: a sale is not to the paisa.
  // None for a Nifty level: the option's price at it is only an estimate.
  const atStop = (t, sell) => num(t?.stop) && num(t.now) && t.now > 0 && num(t.netRs) && num(t.units) && num(sell) && !t.stopEst && !onNifty(t) ? 10 * Math.round((t.netRs + (t.stop - t.now) * t.units - sell * t.stop / t.now) / 10) : null;
  // Marks in per cent of the bar. A stop that is a Nifty level is not on the option's price scale: it is written, never placed there.
  // even: the sale price that gives the money back. net: what a sale now would leave, when it is known.
  function rail(t, even = null, net = null, stopRs = null) {
    if (!t) return { marks: [], now: null, nowText: 'Waiting for the trade', left: '', right: '' };
    const index = onNifty(t), kind = index ? 'NIFTY ' : '';
    const lock = locked(t), stop = num(t.stop) ? `${lock && t.stopKind === 'floor' ? 'PROFIT LOCK' : 'STOP'} ${t.stopEst ? 'about ' : ''}${kind}${px(t.stop)}${t.stopEst && num(t.stopNifty) ? ' · NIFTY ' + px(t.stopNifty) : ''}${num(stopRs) && !index && !t.stopEst ? ' · ' + rs(stopRs) : ''}` : 'STOP not set yet';
    const out = { index, marks: [], left: lock ? '' : stop,
      right: num(t.target) ? `TARGET ${kind}${px(t.target)}` : num(t.targetNifty) ? `TARGET NIFTY ${px(t.targetNifty)}${num(t.niftyToTarget) ? Math.round(t.niftyToTarget) > 0 ? ' · ' + away(t.niftyToTarget) : ' · reached' : ''}` : 'NO FIXED TARGET', now: null, nowText: num(t.now) ? 'NOW ' + px(t.now) : 'NOW ' + DASH };
    const lv = [['PAID', t.paid, 'PAID ' + px(t.paid)], lock ? ['LOCK', t.stop, stop] : ['FLOOR', t.floor, 'FLOOR ' + px(t.floor)]].filter(x => num(x[1]) && x[1] > 0);
    // No target in rupees: as much room above the price paid as down to the stop, so nothing slides while the trade is young.
    const room = !index && !lock && num(t.stop) && num(t.paid) && !num(t.target) ? 2 * t.paid - t.stop : null;
    const all = [...lv.map(x => x[1]), t.now, ...(index ? [] : [t.stop, t.target ?? t.best, room])].filter(x => num(x) && x > 0);
    if (!num(t.now) || all.length < 2) return out;
    let lo = Math.min(...all), hi = Math.max(...all); if (hi - lo < .02 * t.now) { const mid = (hi + lo) / 2; lo = mid - .01 * t.now; hi = mid + .01 * t.now; }
    if (index || lock || !num(t.stop)) lo -= .12 * (hi - lo); if (index || !num(t.target) && !num(t.best)) hi += .12 * (hi - lo);
    const at = x => Math.max(0, Math.min(100, 100 * (x - lo) / (hi - lo)));
    out.now = at(t.now); out.even = num(even) && even > lo && even < hi ? at(even) : null;
    out.tone = num(t.paid) && t.now >= t.paid && (num(net) ? net > 0 : t.now >= (num(even) ? even : t.paid)) ? 'for' : 'against';
    out.marks = lv.map(([k, x, text]) => ({ k, at: at(x), text })).sort((a, b) => a.at - b.at);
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
<div class="lc-big"><b class="lc-total"></b><div class="lc-says"><span class="lc-word"><i aria-hidden="true"></i><span class="lc-wtext"></span><span class="lc-alt"></span></span><span class="lc-count"></span><span class="lc-note"></span></div></div>
<div class="lc-scale" aria-hidden="true"><s></s><s></s><u></u><div class="lc-at"><i></i></div></div><div class="lc-ends" aria-hidden="true"><span>−100</span><span>0</span><span>+100</span></div></div>
<div class="lc-mid"><div class="lc-trail"></div><div class="lc-skips"><small>THE OTHER SIDE</small><div class="lc-other"><b></b><strong></strong><span></span></div><small class="lc-skhead"></small>${'<p><b></b><span></span></p>'.repeat(2)}</div></div>
<div class="lc-money"><div class="lc-cap"><small class="lc-mlabel"></small><span class="lc-mtag"></span></div><b class="lc-rs"></b><div class="lc-pct"><b class="lc-ma"></b><span class="lc-mb"></span></div><span class="lc-mc"></span><span class="lc-md"></span></div>
</div>
<div class="lc-low"><div class="lc-rail"><div class="lc-now"><b></b></div><div class="lc-bar" aria-hidden="true"><u></u><div class="lc-mk"><i></i></div><div class="lc-mk"><i></i></div><div class="lc-mk lc-even"><i></i></div><div class="lc-mk lc-mnow"><i></i></div></div>
<div class="lc-labels"><span class="lc-stop"></span><span class="lc-l"></span><span class="lc-l"></span><span class="lc-target"></span></div></div>
<div class="lc-waits">${'<p><b></b><em></em><span></span></p>'.repeat(2)}</div></div>
<div class="lc-foot"><span class="lc-receipt"></span><span class="lc-proof"></span></div>
</div>`;
  const TILES = `<ul class="lc-tiles" aria-label="The nine answers behind the total">${NINE.map(() => '<li><span class="lt-name"></span><b></b><u aria-hidden="true"><i></i></u><small></small></li>').join('')}</ul>`;
  const SMALL = '<div class="lc-small">' + '<div><small></small><b></b><span></span></div>'.repeat(3) + '</div>';

  // tileHost, smallHost: the page's own boxes; without them everything stands inside the card's box.
  function mount(host, opt = {}, tileHost = null, smallHost = null) {
    host.innerHTML = HTML + (tileHost ? '' : TILES) + (smallHost ? '' : SMALL); if (tileHost) tileHost.innerHTML = TILES; if (smallHost) smallHost.innerHTML = SMALL;
    const g = q => host.querySelector(q), all = q => [...host.querySelectorAll(q)];
    // Every write is skipped when nothing changed, so an unchanged publication costs no page layout.
    const put = (e, s) => { if (e._t !== s) { e._t = s; e.textContent = s; } }, cls = (e, s) => { if (e._c !== s) { e._c = s; e.className = s; } };
    const css = (e, k, s) => { const q = '_' + k; if (e[q] !== s) { e[q] = s; e.style[k] = s; } }, data = (e, k, s) => { const q = '_d' + k; if (e[q] !== s) { e[q] = s; e.dataset[k] = s; } }, tip = (e, s) => { if (e._h !== s) { e._h = s; e.title = s; } };
    const N = Object.fromEntries('sr name own fresh freshw leg lots near time sum plus minus total word wtext alt count note at skhead mlabel mtag rs ma mb mc md stop target receipt proof'.split(' ').map(q => [q, g('.lc-' + q)]));
    const card = g('.lc'), fill = g('.lc-scale u'), skips = all('.lc-skips p').map(p => [...p.children]), other = [...g('.lc-other').children], waits = all('.lc-waits p').map(p => [p, ...p.children]);
    const nowMark = g('.lc-mnow'), evenMark = g('.lc-even'), marks = all('.lc-mk').slice(0, 2), labels = all('.lc-l'), nowText = g('.lc-now b'), done = g('.lc-bar u'), tiles = [...(tileHost || host).querySelectorAll('.lc-tiles li')].map(li => [li, ...li.children]);
    const smalls = [...(smallHost || host).querySelectorAll('.lc-small > div')].map(e => [e, ...e.children]), icon = g('.lc-word i');
    // The page's own health check compares these three with the score's view, so they are marked only while they show it.
    const mark = (e, k, on) => { if (e._live !== on) { e._live = on; if (on) e.dataset.live = k; else delete e.dataset.live; } };
    const pen = root.ApexScoreTrail?.mount(g('.lc-trail'), opt); let wide = 1200, ch = 8.6, turn = 0, last = null, beat = 0, said = '', saidAt = -1e9;
    (opt.watch || (f => { const o = new root.ResizeObserver(q => f(q[0].contentRect.width)); o.observe(g('.lc-bar')); }))(w => { if (w > 0) { wide = w; ch = root.innerWidth >= 1700 ? 10.6 : 8.6; if (last) drawRail(last); } });
    const calm = opt.calm || (() => root.matchMedia('(prefers-reduced-motion: reduce)').matches);

    function drawRail(m) {
      const r = m.rail; if (!r) return;
      put(N.stop, r.left); put(N.target, r.right); put(nowText, r.nowText);
      const nw = nowText._t.length * (ch + 1.4), nx = r.now == null ? 0 : Math.max(0, Math.min(wide - nw, r.now / 100 * wide - nw / 2));
      css(nowText, 'transform', `translateX(${Math.round(nx)}px)`); css(nowMark, 'transform', `translateX(${(r.now ?? 0).toFixed(2)}%)`); css(nowMark, 'visibility', r.now == null ? 'hidden' : 'inherit');
      const paid = r.marks.find(q => q.k === 'PAID'), a = paid && r.now != null ? Math.min(paid.at, r.now) : 0, b = paid && r.now != null ? Math.max(paid.at, r.now) : 0;
      css(done, 'transform', `translateX(${a.toFixed(2)}%) scaleX(${((b - a) / 100).toFixed(4)})`); data(done, 'tone', r.tone ?? 'against');
      css(evenMark, 'transform', `translateX(${(r.even ?? 0).toFixed(2)}%)`); css(evenMark, 'visibility', r.even == null ? 'hidden' : 'inherit');
      const xs = spread(r.marks, r.left, r.right, wide, ch);
      for (let i = 0; i < 2; i++) { const q = r.marks[i]; put(labels[i], q ? q.text : ''); tip(labels[i], q && q.k === 'PAID' ? m.paidTip || '' : ''); css(marks[i], 'visibility', q ? 'inherit' : 'hidden'); if (q) { css(marks[i], 'transform', `translateX(${q.at.toFixed(2)}%)`); css(labels[i], 'transform', `translateX(${xs[i]}px)`); data(marks[i], 'k', q.k); data(labels[i], 'k', q.k); } }
    }
    function draw(m, line, now = 0) {
      last = m;
      data(card, 'status', m.status); data(card, 'near', m.near); data(card, 'pane', m.pane); data(card, 'low', m.rail ? 'rail' : 'waits'); data(card, 'shows', m.shows); data(card, 'waiting', m.waiting);
      put(N.name, m.name); tip(N.name, m.what); put(N.own, m.own); put(N.freshw, m.fresh); data(N.fresh, 'tone', m.freshTone);
      put(N.leg, m.leg); cls(N.leg, 'lc-leg' + (m.dashed ? ' off' : '') + (m.side ? ' ' + m.side.toLowerCase() : '')); put(N.lots, m.lots); put(N.time, m.time);
      put(N.near, m.nearText);
      const f = line && !line.old && m.status === 'held' && Math.abs(line.step) >= (root.ApexScoreTrail?.CFG.flash ?? 5) && !calm();
      if (line && line.at !== beat) { beat = line.at; if (f) { turn ^= 1; N.total._f = ` f${turn} ${line.step > 0 ? 'up' : 'dn'}`; } else N.total._f = ''; }
      put(N.total, m.total); tip(N.total, m.totalTip); cls(N.total, 'lc-total t-' + m.tone + (m.hollow ? ' hollow' : '') + (m.total.length > 3 ? ' long' : '') + (m.status === 'held' ? N.total._f || '' : ''));
      put(N.plus, '▲ FOR ' + (m.plus ?? '')); put(N.minus, '▼ AGAINST ' + (m.minus ?? '')); css(N.sum, 'visibility', m.plus == null ? 'hidden' : 'inherit');
      put(icon, m.icon); put(N.wtext, m.word); put(N.alt, m.alt); mark(N.total, 'total', m.mirror); mark(N.wtext, 'word', m.mirror && !m.selling); mark(N.leg, 'leg', m.mirror); cls(N.word, 'lc-word w-' + m.wordTone); put(N.count, m.count); tip(N.count, m.countTip); put(N.note, m.age || m.note); cls(N.note, 'lc-note' + (m.age ? ' warn' : ''));
      css(N.at, 'visibility', m.pct == null ? 'hidden' : 'inherit'); css(N.at, 'transform', `translateX(${(m.pct ?? 50).toFixed(1)}%)`);
      const d = (m.pct ?? 50) - 50; css(fill, 'transform', `scaleX(${(d / 50).toFixed(3)})`); data(fill, 'tone', m.tone);
      pen?.draw(m.pane === 'line' ? line : null, m.final);
      put(other[0], m.other.leg); put(other[1], m.other.text); cls(other[1], 't-' + m.other.tone); put(other[2], m.other.more);
      put(N.skhead, m.skips.count ? 'SIGNALS NOT TAKEN TODAY · ' + m.skips.count : 'SIGNALS NOT TAKEN TODAY'); skips.forEach(([a, b], i) => { const k = m.skips.rows[i]; put(a, k ? k.head : i ? '' : m.skips.none); put(b, k ? k.why : ''); tip(b, k ? k.why : ''); });
      const M = m.money; put(N.mlabel, M.label); tip(N.rs, M.tip || ''); put(N.mtag, M.tag); put(N.rs, M.text); cls(N.rs, 'lc-rs t-' + M.tone + (M.hollow ? ' hollow' : '')); put(N.ma, M.a); cls(N.ma, 'lc-ma t-' + M.aTone); put(N.mb, M.b); tip(N.mb, /▼/.test(M.b) ? 'This trade only: its best, and how much of that is gone.' : ''); put(N.mc, M.c); put(N.md, M.d || '');
      drawRail(m);
      waits.forEach(([p, a, e, b], i) => { const w = m.waits[i]; put(a, w ? w.name : ''); put(e, w ? w.side : ''); cls(e, w ? w.side.toLowerCase() : ''); put(b, w ? w.text : i || m.rail ? '' : m.status === 'closed' ? 'No buying until the next session' : 'Waiting for the two live books'); tip(p, w ? w.text : ''); cls(p, w ? w.used ? 'used' : w.points != null && w.points <= 10 ? 'close' : '' : 'none'); });
      put(N.receipt, m.foot); tip(N.receipt, m.footMore); put(N.proof, m.proof);
      m.tiles.forEach((q, i) => { const [li, n, b, , sm] = tiles[i], bar = tiles[i][3].firstElementChild; cls(li, 'k-' + (q.wait ? 'wait' : q.tone) + (q.hollow ? ' hollow' : q.low && !q.wait ? ' low' : '')); put(n, q.name); put(b, q.text); put(sm, q.sub); tip(li, q.say || ''); css(bar, 'transform', `scaleX(${q.bar.toFixed(3)})`); });
      m.small.forEach((q, i) => { const [e, a, b, s] = smalls[i]; put(a, q.label); put(b, q.text); cls(b, q.long ? 'lc-two' : q.tone ? 't-' + q.tone : ''); put(s, q.more); tip(e, q.tip); });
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
      keep(key, v, t, now) {
        kept = { key, t: t && { src: t.src, strike: t.strike, side: t.side, expiry: t.expiry, fill: t.fill, lots: t.lots, bestRs: t.bestRs }, v: { total: v.total, shown: v.shown, tone: v.tone, answered: v.answered, possible: v.possible, at: v.at, rows: (v.rows || []).map(r => ({ id: r.id, name: r.name, points: r.points, state: r.state, counted: r.counted })) } };
        if (now - saved >= LIM.save) { saved = now; this.save(); }
      },
      save() { if (!kept || !store) return; try { store.setItem(STORE, JSON.stringify(kept)); } catch { /* full or private: memory only */ } },
      trade() { if (kept) return kept.t; try { return JSON.parse(store.getItem(STORE) || 'null')?.t || null; } catch { return null; } },
      get(key) {
        if (kept?.key === key) return kept.v;
        try { const j = JSON.parse(store.getItem(STORE) || 'null'); if (good(j, key)) { kept = j; return j.v; } } catch { /* damaged: dropped */ }
        return null;
      }
    };
  }

  // One controller: takes both views, feeds the line, keeps the last score, gives the drawing.
  function control(opt = {}) {
    const clock1 = opt.clock || (() => root.performance.now() / 1000), wall = opt.wall || (() => Date.now() / 1000);
    const mem = memory(opt), trail = root.ApexScoreTrail?.create({ store: opt.store, clock: clock1 });
    const seen = { v: { at: null, base: 0, got: 0 }, t: { o: null, base: 0, got: 0 } }; let points = { key: '', by: {} }, other = null, first = false, stop = { key: '', rs: null };
    // The age as given, or the time since this very reading first came, whichever is longer. A frozen view cannot look fresh.
    const ageOf = (s, o, id) => { if (!o) return null; const now = clock1(), a = num(o.ageMs) ? o.ageMs / 1000 : 0; if (id == null || s.at !== id) { s.at = id; s.base = a; s.got = now; } return Math.max(a, s.base + now - s.got); };
    function step(v, t) {
      t = last(t, mem.trade());
      const now = clock1(), vAge = ageOf(seen.v, v, v?.at ?? null), tAge = t && t.ageMs === null && t.status === 'held' ? null : ageOf(seen.t, t, t ? t.at ?? [t.now, t.netRs, t.heldS, t.status].join('|') : null);
      const st = t ? t.status : v?.held ? 'held' : 'flat', live = st === 'held', past = (st === 'sold' || st === 'closed') && !!t?.src, own = live || past ? keyOf(t || v) : null;
      const at = secs(v?.at), mine = live && !!v && v.held && (!t || same(v, t));
      // The first total of the day with enough answers: until it has come the flat card waits (model: early). A tab left open over the night starts anew.
      if (st === 'flat' && /not open yet/.test(txt(t?.why))) first = false; else if (st !== 'flat' || v && !v.held && num(v.total) && enough(v) && (state(v.state) === 'live' || state(v.state) === 'paused' && num(at) && clock(at) >= '09:15')) first = true;
      const where = own || leg(v) + '|' + (v?.key ?? ''), before = own ? mem.get(own) : null;
      if (points.key !== where) points = { key: where, by: {} };
      // Page opened again: a reading that has not answered yet keeps the last answer of this purchase, as old as it really is.
      if (mine && before && num(at) && !points.back) { points.back = true; for (const r of before.rows) if (num(r.points) && r.counted !== false) points.by[r.id] ??= { p: r.points, at: now - Math.max(0, at - before.at) }; }
      if (mine && num(v.total) && num(at) && enough(v)) {      // a total of one or two answers is shown, never remembered
        mem.keep(own, { ...v, at }, t, now);
        const tin = bought(t || v, at), by = Object.fromEntries((v.rows || []).map(r => [r.id, r]));
        if (trail && num(tin) && state(v.state) === 'live') trail.push({ key: own, tin: Math.min(tin, at), at, total: parse(v.shown) ?? v.total, n: v.answered, of: v.possible, whole: [...HELD_ONLY].every(id => num(by[id]?.points) && by[id].counted !== false) });
      }
      if (v && (mine || !live && !past)) for (const r of v.rows || []) if (num(r.points) && r.counted !== false && state(r.state) === 'live') points.by[r.id] = { p: r.points, at: now - (num(r.ageMs) ? r.ageMs / 1000 : 0) };
      if (own) trail?.load(own);
      // The figure at the stop stands still: counted once for this purchase and this stop price (the charge of selling moves a little with every bid).
      const sk = live && num(t?.stop) ? own + '|' + t.stop.toFixed(2) : ''; if (stop.key !== sk) stop = { key: sk, rs: null };
      if (sk && stop.rs == null && mine && num(v.cost?.sell)) stop.rs = atStop(t, v.cost.sell);
      // Without a trade: the other side of the same strike. A silence of up to a minute leaves it there with its age.
      if (v && !v.held && v.other && leg(v.other)) other = { ...v.other, of: leg(v), at: now }; else if (!v || v.held || other?.of !== leg(v) || now - other.at > LIM.old) other = null;
      // Ages of the stored points and of the trade are counted on this clock; times of day come from the publication or the laptop.
      const m = model(v, t, { vAge, tAge, kept: own ? mem.get(own) : null, points: points.by, first, stopRs: stop.rs, names: root.ApexBooks, now, day: isoDay(at ?? secs(t?.at) ?? wall()), other: other && { ...other, age: now - other.at } });
      if (m.money.hollow) m.money.tag = num(secs(t.at)) ? 'OLD ' + clock(secs(t.at)) : tAge == null ? 'OLD' : 'OLD ' + clock(wall() - tAge);
      return { m, line: own && trail ? trail.view(own) : null, now };
    }
    return { step, save() { trail?.save(); mem.save(); } };
  }

  function start() {
    const host = root.document.getElementById('liveCard'); if (!host || host._live) return;
    host._live = true;
    const ctl = control(), ui = mount(host, {}, root.document.getElementById('liveTiles'), root.document.getElementById('liveSmall')); let queued = false;
    const view = q => { try { return q?.view?.() || null; } catch { return null; } };
    const doc = root.document;
    let ready = null;
    const paint = () => { if (!ready || doc.hidden) { queued = false; return; } const q = ready; ready = null; queued = false; ui.draw(q.m, q.line, q.now); };
    // Taken in at every publication, also in a hidden tab, so the line has no hole. Drawn once a frame, only when seen.
    const take = () => { ready = ctl.step(view(root.ApexInsights), view(root.ApexTrade)); if (!queued && !doc.hidden) { queued = true; root.requestAnimationFrame(paint); } };
    // A new score is drawn at once: the page tells it once a publication, inside its own frame. Trade prices come faster and wait for the next frame.
    doc.addEventListener('apex:view', () => { take(); paint(); }); doc.addEventListener('apex:trade', take);
    doc.addEventListener('visibilitychange', () => { queued = false; if (doc.hidden) ctl.save(); else take(); });
    root.addEventListener('pagehide', ctl.save);
    root.setInterval(take, 1000);      // ages count on when nothing arrives
    take();
  }
  root.ApexLiveCard = Object.freeze({ LIM, NINE, model, parts, rail, spread, control, mount, start });
  if (root.document) { if (root.document.readyState === 'loading') root.document.addEventListener('DOMContentLoaded', start); else start(); }
})(typeof window !== 'undefined' ? window : globalThis);
