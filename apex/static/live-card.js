// The live card (#liveCard), its nine tiles (#liveTiles) and three small cards (#liveSmall). DISPLAY ONLY: it draws what ApexInsights.view() and ApexTrade.view() give.
// It computes no score and no rule. Four promises:
//   1. The same boxes, in the same places and heights, in every state. Nothing is hidden, added or rebuilt.
//   2. An old value stays, dated. After 60 s it turns hollow, says OLD and the time, and no word stands beside it.
//      One reading of the nine that is waiting is a normal state: neutral, with its last answer and that answer's age.
//   3. A score is shown only for the option and the purchase it was made for. Otherwise the place says WAITING.
//   4. FOR minus AGAINST is printed only when the tiles really add up to the total.
(function (root) {
  'use strict';
  const LIM = Object.freeze({ tag: 3, old: 60, say: 10, save: 5, bids: 6 }); // seconds; the same as SALE.fresh_s (insight-model.js), see there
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
  const like = (a, b) => a == null || b == null || a === '' || b === '' || typeof a !== typeof b ? true : num(a) ? Math.abs(secs(a) - secs(b)) < .00001 : a === b;
  const iso = e => (/^\d{4}-\d\d-\d\d/.exec(txt(e)) || [''])[0];
  // The score and the trade speak of the same option and the same purchase.
  const same = (v, t) => !!v && !!t && leg(v) !== '' && leg(v) === leg(t) && like(iso(v.expiry), iso(t.expiry)) && like(v.fill, t.fill);
  const keyOf = t => [leg(t), iso(t.expiry), num(t.fill) ? secs(t.fill) : t.fill ?? '', txt(t.src)].join('|');
  // A receipt is history. The market panel follows the current candidate
  // immediately, even during the trade view's 60-second sale notice.
  function last(t, was) {
    if (t?.status === 'sold') return { ...t, status: 'flat', src: null, name: null, strike: null,
      side: null, expiry: null, fill: null, lots: null, units: null, netRs: null, netPct: null, bestRs: null };
    const r = t?.receipt;
    if (!r || t.status !== 'closed') return t;
    const src = t.src || r.src, o = leg(t) ? t : r; if (!src || !leg(o)) return t;
    const w1 = was && was.src === src && leg(was) === leg(o) && like(was.fill, r.t_in) && (!r.in || !num(secs(was.fill)) || clock(secs(was.fill)) === txt(r.in)) ? was : {};
    return { ...t, status: 'closed', src, name: t.name || r.name, strike: o.strike, side: o.side, netRs: t.netRs ?? r.rs, netPct: t.netPct ?? r.pct, lots: t.lots ?? w1.lots, expiry: t.expiry ?? txt(r.key).split('|')[2] ?? w1.expiry, fill: t.fill ?? r.t_in ?? w1.fill, bestRs: t.bestRs ?? r.bestRs ?? w1.bestRs, tradeBackRs: t.tradeBackRs ?? r.backRs ?? null };
  }
  const bought = (t, at) => { const f = secs(t.fill); return num(f) && f > 1e9 ? f : num(t.heldS) && num(at) ? at - t.heldS : null; };

  const validPct = p => num(p) && p >= 0 && p <= 100;
  const pct = p => +p.toFixed(1) + '%';
  // The pair publishes observed win rates. Its model_p and the score are never substitutes.
  function odds(t, wall, age) {
    const w = t?.chance, b = w?.band, p = w?.p_show ?? w?.p;
    const ref = ['entry reference', 'book record'].includes(w?.source), pair = w?.basis === 'pair';
    const label = ref ? 'First minute · book wins' : pair ? 'Similar trades ending in profit' : 'Ends in profit · estimate';
    const base = { label, value: DASH, why: '', note: '' };
    const unavailable = why => ({ ...base, label: 'Ends in profit · unavailable', why });
    if (!w) return unavailable('No probability published for this trade');
    if (w.source === 'unavailable' || !validPct(p)) return unavailable(txt(w.reason) || 'No valid estimate');
    if (state(t.state) !== 'live' || age == null || age > 5) return unavailable('Waiting for a fresh trade price');
    const elapsed = num(w.at) && num(wall) ? wall - w.at : null;
    if (elapsed == null || elapsed < -2 || elapsed > 5 || num(w.age) && w.age < 0) return unavailable('Waiting for a fresh probability update');
    if (w.method === 'summit_net_v1' && t.heldS > 1800) return unavailable('Beyond the 30-minute validation window');
    const sample = (wins, n) => Number.isInteger(n) && n > 0 && Number.isInteger(wins) && wins >= 0 && wins <= n ? wins + ' of ' + n + ' won' : '';
    const stamp = clock(w.at), range = validPct(b?.low) && validPct(b?.high) && b.low <= b.high ? 'range ' + Math.round(b.low) + '–' + Math.round(b.high) + '%' : '';
    if (ref) {
      if (w.source === 'entry reference' && t.heldS > 60) return unavailable('Waiting for the first held estimate');
      return { label, rate:p, value: pct(p), why: [sample(w.book_won, w.book_n), w.last ? 'through ' + day(w.last) : 'historical'].filter(Boolean).join(' · '), note: 'Book reference only · ' + stamp };
    }
    if (pair && (w.source !== 'held estimate' || !sample(b?.won, b?.n) || b.n < 25 || !Number.isInteger(b.days) || b.days < 15))
      return unavailable('Insufficient comparable trades or days');
    const count = pair ? sample(b.won, b.n) : b?.n > 0 ? b.n + ' historical trades' : 'Historical model';
    return { label, rate:p, low:range ? b.low : null, high:range ? b.high : null, value: pct(p), why: [count, b?.days > 0 ? b.days + ' days' : '', range].filter(Boolean).join(' · '),
      note: [stamp, pair ? 'Pair · top bid' : txt(w.source), w.clipped ? 'input capped' : ''].filter(Boolean).join(' · ') };
  }

  // Compare the displayed contributions, never add a second stock or book vote.
  // Retain at most one observation per second, for just this exact purchase.
  function comparisons() {
    let key = '', samples = [], prior = null, lastAt = null;
    return (m, id, at, fresh) => {
      if (key !== id || !fresh || !num(at) || lastAt !== null && (at < lastAt || at - lastAt > 5)) {
        key = id; samples = []; prior = lastAt = null;
      }
      if (!fresh || !num(at)) return null;
      const points = m.tiles.map(x => x.points);
      if (lastAt !== at) {
        const prev = samples.at(-1);
        const row = { at, points, total: parse(m.total) };
        if (prev && Math.floor(prev.at) === Math.floor(at)) samples[samples.length-1] = row;
        else samples.push(row);
        while (samples.length && at - samples[0].at > 65) samples.shift();
        prior = null;
        for (const s of samples) { if (s.at > at - 60) break; prior = s; }
        lastAt = at;
      }
      if (!prior) return null;
      const from = prior.points;
      if (points.some((x,i) => num(x) !== num(from[i]))) return { coverage: true };
      const delta = parse(m.total) - prior.total;
      const changes = points.map((n,i) => num(n) ? n - from[i] : 0);
      const biggest = changes.reduce((ix,d,i) => (delta ? d * Math.sign(delta) > changes[ix] * Math.sign(delta) : Math.abs(d) > Math.abs(changes[ix])) ? i : ix, 0);
      return { delta, from: prior.total, changes, biggest, was: from[biggest] };
    };
  }

  const unitsOf = n => inr.format(n) + ' units';
  function saleStatus(t, quote, priceLive) {
    if (!quote || !num(t?.units) || t.units <= 0 || quote.of !== t.units)
      return { net:null, tag:'Awaiting bids' };
    const f = quote.full, b = t.bidCheck;
    let tag = txt(quote.reason);
    if (!priceLive) tag ||= 'Price paused';
    else if (!num(quote.ageMs) || quote.ageMs < 0 || quote.ageMs > 1000 * LIM.bids || quote.state === 'old') tag ||= 'Bids out of date';
    else if (quote.units !== t.units) tag ||= num(quote.units) ? 'Bids for ' + inr.format(quote.units) + ' of ' + inr.format(t.units) : 'Check bid size';
    else if (!num(quote.net)) tag ||= 'Full exit unknown';
    else if (f && b && b.at >= f.quoteAt - .00005) {
      if (!num(b.bid) || b.bid <= 0 || !num(b.ask) || b.ask < b.bid ||
          num(f.bid) && Math.abs(b.bid - f.bid) > .011 || num(f.avg) && b.bid + .011 < f.avg) tag = 'Bid changed';
      else if (num(f.top) && num(b.qty) && b.qty < f.top) tag = 'Bid size fell';
      else if (num(b.revised) && b.revised > f.at + .00005) tag = 'Awaiting new depth';
    }
    return { net:tag ? null : quote.net, tag };
  }
  function lastPriceLine(t,live){
    const mark=num(t?.netRs)?rs(t.netRs)+(num(t.netPct)?' ('+sg(+t.netPct.toFixed(1))+'%)':''):DASH;
    return (live?'Last price P&L ':'Last known P&L ')+mark+' before exit fee';
  }
  function saleDisplay(t, quote, M, priceLive) {
    const {net:sale,tag} = saleStatus(t,quote,priceLive);
    const full = quote?.of === t.units && quote?.full;
    const historical = sale == null && num(full?.net) && num(full.at);
    const value = historical ? full.net : sale;
    const age = num(quote?.ageMs) && quote.ageMs>=0 ? (quote.ageMs<1000 ?
      Math.round(quote.ageMs)+' ms' : (quote.ageMs/1000).toFixed(1)+' s')+' ago' : '';
    const at = full ? clock(full.at) : '';
    const basis = full?.basis === 'top' ? 'Top bid' : 'Bid sweep';
    const detail = full ? [basis, num(full.avg) ? rup(full.avg) : '', '·', unitsOf(t.units), '·', at].filter(Boolean).join(' ') : '';
    // A best that never paid its costs (tradeBackRs null) is a loser, not a gain given back.
    const peak = num(t.tradeBackRs) && num(t.bestRs) && t.bestRs > 0 ? t.bestRs : null;
    const back = peak ? Math.max(0, t.tradeBackRs) : null;
    const lost = back == null ? '' : back < .5 ? 'At peak' : back >= peak ? 'All gains gone' :
      'Gave back ' + rs(back).slice(1) + ' (' + Math.min(99,Math.round(100 * back / peak)) + '%)';
    return { label:historical ? 'LAST BID · AFTER FEES' : 'IF SOLD · AFTER FEES',
      text:value == null ? DASH : rs(value), tag:historical ? 'PAST · ' + age : (tag || age), historical, at,
      tone:sale == null || !Math.round(sale) ? 'even' : sale > 0 ? 'for' : 'against',
      tip: historical ? 'Historical full-size estimate at ' + at + '. No current sale value. ' + tag :
        sale == null ? 'No fresh, priced bid for the entire position. The last traded price cannot establish a full sale.' :
        'Latest estimate for ' + unitsOf(t.units) + ' at observed bids, after both fees. A paper estimate, not a guaranteed fill.',
      a: historical ? tag + ' · ' + at + ' · no live estimate' : sale == null ? 'No current full-size estimate' :
        detail || (quote.est ? 'Estimated entry' : 'Paper estimate') + ' · ' + unitsOf(t.units),
      b: lastPriceLine(t,priceLive),
      peak: peak ? 'Peak before exit fee ' + rs(peak) : 'No positive peak recorded', lost:priceLive ? lost : 'Price paused',
      fraction: back == null ? null : Math.max(0, Math.min(1, 1 - back / peak)),
      rs: sale, cost: num(full?.fees) ? (historical ? 'Prior fees ' : 'Fees ') + rup(full.fees) +
        (full.est ? ' · estimated entry' : ' · paper estimate') : M.fees || M.d };
  }

  // ---- 29 Dec · the price board: every price of the open trade as its own labelled tile, and the reach of the target by distance.
  // DISPLAY ONLY. Nothing here is a rule: the engine's own stop, target and floor are shown as the trade view gives them.
  const NONE = '—', rup = x => '₹' + px(x), pc = x => (sg(+x.toFixed(1)) || '0') + ' %';
  const pts = x => x > 0 && x < 1 ? (x < .01 ? '<0.01' : +x.toFixed(2)) + ' pt' : Math.round(x) + (Math.round(x) === 1 ? ' pt' : ' pts');
  const niftyGap = d => d > 0 ? pts(d) + ' away' : 'Reached';
  const premiumGap = (d, suffix, end) => d > 1e-9 ? (d < .005 ? '<₹0.01' : rup(d)) + suffix : end;
  const lines = a => a.filter(Boolean).join(' · ');
  const priceTone = (x, paid) => !paid || !num(x) || Math.abs(x - paid) < .005 ? '' : x > paid ? 'for' : 'against';
  function nowTile(paid, now, bid, ask, live, at) {
    const q = { k: 'now', label: 'NOW', text: NONE, tag: '', sub: 'No price received yet', tone: '' };
    if (!now) return q;
    q.text = rup(now);
    q.tag = paid ? pc((now / paid - 1) * 100) : '';
    q.tone = priceTone(now, paid);
    q.sub = live ? lines([num(bid) && bid > 0 ? 'Bid ' + px(bid) : 'No bid', num(ask) && ask > 0 ? 'Ask ' + px(ask) : 'No ask']) :
      num(secs(at)) ? 'Last seen ' + clock(secs(at)) : 'Price paused';
    return q;
  }
  // Highest and lowest option price since the purchase: the engine's marks, what this tab kept, and the price now. None recorded: null.
  function extent(t, kept) {
    const ok = x => num(x) && x > 0, now = ok(t?.now) ? [t.now] : [];
    const hi = [t?.premiumHigh, t?.best, kept?.priceHigh].filter(ok), lo = [t?.premiumLow, kept?.priceLow].filter(ok);
    return { high: hi.length ? Math.max(...hi, ...now) : null, low: lo.length ? Math.min(...lo, ...now) : null };
  }
  // k: the cost of this purchase (or null). cash: saleDisplay(). live: the price is fresh. ext: {high, low, highAt, lowAt}.
  function board(t, k, cash, live, ext) {
    const ok = x => num(x) && x > 0, paid = ok(t.paid) ? t.paid : null, now = ok(t.now) ? t.now : null, index = onNifty(t), base = ok(t.entry) ? t.entry : paid;
    const vs = (x, of = paid) => of && num(x) ? pc((x / of - 1) * 100) : '', tone = x => priceTone(x, paid);
    const tile = (k1, label, text, tag, sub, tn = '') => ({ k: k1, label, text, tag: tag || '', sub: sub || '', tone: tn });
    const seen = t.rangeSampled ? 'observed' : '';
    const arm = ok(t.floor) && t.stopKind !== 'floor' ? 'floor ' + rup(t.floor) + ' armed' : !ok(t.floor) && ok(t.floorArms) ? 'lock arms at ₹' + paisaUp(t.floorArms) : '';
    const out = [];
    out.push(paid ? tile('paid', 'BOUGHT AT', rup(paid), '', ok(t.entry) && Math.abs(t.entry - paid) >= .005 ? 'Rule price ' + rup(t.entry) : k?.est === true ? 'Estimated fill price' : num(t.units) && t.units > 0 ? unitsOf(t.units) : '') :
      tile('paid', 'BOUGHT AT', NONE, '', 'Fill price not received yet'));
    out.push(nowTile(paid, now, t.bid, t.ask, live, t.at));
    out.push(ext.high != null ? tile('best', 'BEST SINCE BUY', rup(ext.high), vs(ext.high), lines([ext.highAt ? 'at ' + ext.highAt : '', seen]), tone(ext.high)) : tile('best', 'BEST SINCE BUY', NONE, '', 'Not recorded yet'));
    out.push(ext.low != null ? tile('low', 'LOWEST SINCE BUY', rup(ext.low), vs(ext.low), lines([ext.lowAt ? 'at ' + ext.lowAt : '', seen]), tone(ext.low)) : tile('low', 'LOWEST SINCE BUY', NONE, '', 'Not recorded yet'));
    if (num(t.target) && !index) {
      const gap = now ? t.target - now : null;
      out.push(tile('target', 'TARGET', rup(t.target), vs(t.target, base), gap == null ? 'Distance not known' : premiumGap(gap, ' away', 'Reached')));
    } else if (num(t.targetNifty) || index && num(t.target)) {
      const d = t.niftyToTarget;
      out.push(tile('target', 'TARGET · NIFTY', px(num(t.targetNifty) ? t.targetNifty : t.target), '', lines([num(d) ? niftyGap(d) : 'Nifty distance not known', 'no fixed option-price target'])));
    } else out.push(tile('target', 'TARGET', NONE, '', 'No target set for this trade'));
    if (!num(t.stop)) out.push(tile('stop', 'STOP', NONE, '', lines(['Stop not set yet', arm])));
    else if (index || t.stopEst && num(t.stopNifty)) {
      const d = t.niftyToStop;
      out.push(tile('stop', 'STOP · NIFTY', px(index ? t.stop : t.stopNifty), '', lines([num(d) ? niftyGap(d) : '', index ? '' : 'option about ' + rup(t.stop), arm])));
    } else {
      const gap = now ? now - t.stop : null;
      out.push(tile('stop', t.stopKind === 'floor' ? 'STOP · LOCKED FLOOR' : 'STOP', rup(t.stop), vs(t.stop, base), lines([gap == null ? '' : premiumGap(gap, ' above it', 'At or below it'), num(t.stopNifty) ? 'Nifty stop ' + px(t.stopNifty) : '', arm])));
    }
    if (num(k?.even) && k.even > 0) {
      const e = +paisaUp(k.even);
      out.push(tile('even', 'BREAK-EVEN', '₹' + paisaUp(k.even), '', lines([k.est ? 'About' : '', 'after charges', now ? now >= e ? 'now ' + rup(now - e) + ' above' : 'now ' + rup(e - now) + ' below' : ''])));
    } else out.push(tile('even', 'BREAK-EVEN', NONE, '', 'Charges not known yet'));
    out.push(soldTile(t,cash));
    return out;
  }
  function soldTile(t,cash){
    const put=t.paid>0&&t.units>0?t.paid*t.units:null,live=num(cash?.rs);
    return {k:'sold',label:cash?.historical?'LAST FULL BID':'IF SOLD NOW',
      text:cash?.historical?cash.text:live?rs(cash.rs):NONE,
      tag:live&&put?pc(100*cash.rs/put):'',
      sub:cash?.historical?cash.at+' · past':live?'after all charges':txt(cash?.tag)||'No bid for the whole quantity',
      tone:live&&cash.tone!=='even'?cash.tone:''};
  }
  // Price position only. The last trade drives the option triggers. Bids belong to the sale estimate.
  function reach(t, live) {
    const out = { value: null, text: NONE, basis: '', tag: '' }, index = onNifty(t), last = num(t.now) && t.now > 0 ? t.now : null;
    const done = (down, up, basis) => {
      if (down <= 0 && up <= 0) return { ...out, basis };
      const p = down <= 0 ? 0 : up <= 0 ? 100 : 100 * down / (down + up);
      const n = Math.round(p), edge = p > 0 && n === 0 ? '<1%' : p < 100 && n === 100 ? '>99%' : '';
      return { value: edge ? p : n, text: edge || n + '%', basis, tag: (live ? '' : 'Last seen · ') + '0% at stop · 100% at target' };
    };
    if (num(t.target) && !index) {
      if (!num(t.stop)) return { ...out, basis: 'Stop not set yet, so no estimate' };
      if (last == null) return { ...out, basis: 'No price received yet' };
      if (!(t.target > t.stop)) return { ...out, basis: 'Stop and target do not leave a range' };
      const up = t.target - last, down = last - t.stop, name = t.stopKind === 'floor' ? 'floor' : 'stop';
      return done(down > 1e-9 ? down : 0, up > 1e-9 ? up : 0, 'Last price · target ' + premiumGap(up, ' away', 'reached') + ' · ' + name + ' ' + premiumGap(down, ' away', 'reached'));
    }
    if (num(t.targetNifty) || index && num(t.target)) {
      const a = t.niftyToStop, b = t.niftyToTarget;
      if (!num(b)) return { ...out, basis: 'Nifty distance to the target not known' };
      if (!num(a)) return { ...out, basis: 'Nifty stop not set, so no estimate' };
      if (!(a + b > 0)) return { ...out, basis: 'Stop and target do not leave a range' };
      // Use the same delta as tradeLevels to compare a premium stop with the Nifty stop.
      const option = (t.stopKind === 'floor' || t.stopKind === 'option') && num(t.stop);
      if (option && (last == null || !num(t.delta) || t.delta === 0)) return { ...out, basis: 'Cannot compare option and Nifty stops yet' };
      const own = option ? (last - t.stop) / Math.abs(t.delta) : null;
      const near = own != null && own < a, d = near ? own : a, what = t.stopKind === 'floor' ? 'option floor' : 'option-price stop';
      return done(d, b, lines(['Nifty target ' + niftyGap(b).toLowerCase(),
        near ? what + (own > 0 ? ' nearer, about ' + pts(own) + ' of Nifty away' : ' reached') : 'stop ' + niftyGap(a).toLowerCase()]));
    }
    return { ...out, basis: 'No target set for this trade' };
  }
  const raceLine = e => e && validPct(e.target) && validPct(e.stop) ? 'Entry model · premium +20% first ' + pct(e.target) + ' · stop first ' + pct(e.stop) +
    (num(e.minutes) && e.minutes > 0 ? ' · within ' + +e.minutes.toFixed(1) + ' min' : '') + (e.guide ? ' · outside history' : '') : '';

  function brief(m, t, comp, fresh, priceLive, stopRs) {
    const held = m.status === 'held', flat = m.status === 'flat';
    const out = { headline:'Waiting for a current reading', change:'', guard:'', guardMore:'', tone:'', riskTone:'' };
    if (m.status === 'closed' || m.final) return { ...out, headline:'Session complete', change:'The remaining figures are historical.', guard:'No open trade' };
    if (!held) {
      const available = m.waits.filter(w=>!w.used && num(w.points)).sort((a,b)=>a.points-b.points);
      const next = available[0];
      if (!flat) {
        out.headline = 'Signal pending';
        out.change = 'Waiting for the account to confirm the purchase.';
      } else if (m.waiting === 'open' || t?.buysFrom) {
        out.headline = m.waiting === 'open' ? 'Waiting for live prices' : 'Watching the opening moves';
        out.change = 'The account needs a confirmed signal before buying.';
      } else if (t?.buysOpen === false) {
        out.headline = 'No new orders'; out.change = txt(t.why) || 'The entry window is closed.';
      } else if (fresh) {
        out.headline = 'Watching ' + m.leg;
        out.change = m.word === 'TAKE' ? 'The score favours entry. The account is still flat.' :
          m.word === 'STAY AWAY' ? 'More evidence opposes this option than supports it.' : 'The account is waiting for a trading signal.';
      } else out.change = 'No current candidate confirmed.';
      out.guard = 'What the books need';
      out.guardMore = next && t?.buysOpen !== false && state(t?.state) === 'live' ?
        [next.name, next.side, next.text].filter(Boolean).join(' · ') :
        (m.waits.length && m.waits.every(w=>w.used) ? 'Both books are done for today.' : 'Waiting for an eligible setup.');
    } else {
      if (m.selling) { out.headline = 'Exit pending'; out.change = 'The account is waiting for a sale price.'; }
      else if (!fresh) out.change = 'The latest score is unconfirmed. Earlier points may still be visible.';
      else if (comp?.coverage) {
        out.headline = 'The readings changed'; out.change = 'Different inputs counted a minute ago. The totals are not directly comparable.';
      } else if (comp) {
        out.headline = comp.delta ? 'Score ' + (comp.delta > 0 ? 'up ' : 'down ') + Math.abs(comp.delta) + ' in 1 min' : 'Score unchanged over 1 min';
        const ix = comp.biggest, leader = m.tiles[ix];
        out.change = comp.changes[ix] ? leader.name + ' moved from ' + sg(comp.was) + ' to ' + sg(leader.points) + ' points.' : 'The same readings contributed the same points.';
        out.tone = comp.delta > 0 ? 'for' : comp.delta < 0 ? 'against' : '';
        if (m.event?.kind === 'change') {
          out.change = out.headline + (comp.changes[ix] ? ' · ' + leader.name + ' ' + sg(comp.was) + ' → ' + sg(leader.points) : '');
          out.headline = m.event.symbol + (m.event.tone === 'for' ? ' now supports this trade' : ' turned against this trade');
          out.tone = m.event.tone;
        }
      } else {
        out.headline = m.event?.kind === 'change' ? m.event.symbol + (m.event.tone === 'for' ? ' now supports this trade' : ' turned against this trade') : 'Since purchase';
        out.change = m.range && num(parse(m.total)) ? 'Score is ' + (m.range.high === parse(m.total) ? 'at its observed high.' :
          (m.range.high - parse(m.total)) + ' points below its observed high.') : 'Collecting the first comparable minute.';
        if (m.event?.kind === 'change') out.tone = m.event.tone;
      }
      out.guard = 'Exit conditions';
      if (!priceLive) out.guardMore = 'Current distance to the exit is unavailable.';
      else if (t.stopEst || onNifty(t)) {
        const level = onNifty(t) ? t.stop : t.stopNifty;
        out.guard = num(level) ? 'Nifty stop ' + px(level) : 'Estimated stop level';
        out.guardMore = 'The option price at that level is uncertain.';
      } else if (num(t.stop) && num(t.now)) {
        const space = +(t.now - t.stop).toFixed(2);
        const name = t.stopKind === 'floor' ? 'floor' : 'stop';
        out.guard = space > 0 ? '₹' + px(space) + ' above ' + name : 'At or below ' + name;
        out.guardMore = num(stopRs) ? 'At ₹' + px(t.stop) + ', estimated net ' + rs(stopRs) + ' if filled there.' :
          'Trigger ₹' + px(t.stop) + ' · fill price may differ.';
        if (m.near === 'stop' || m.near === 'lock' || space <= 0) out.riskTone = 'against';
      } else out.guardMore = 'No fixed premium stop reported.';
      if (m.selling) { out.guard = 'Waiting for fill'; out.guardMore = 'The position is still open.'; }
    }
    if (fresh) {
      const ranked = m.tiles.filter(q=>num(q.points) && q.points !== 0).sort((a,b)=>b.points-a.points);
      const pos = ranked.find(q=>q.points > 0), neg = ranked.at(-1)?.points < 0 ? ranked.at(-1) : null;
      out.for = pos ? pos.name + ' ' + sg(pos.points) : 'No positive points';
      out.against = neg ? neg.name + ' ' + sg(neg.points) : 'No negative points';
    }
    return out;
  }

  // Keep the observed extrema independent of the chart's settled change baseline.
  // Only the same instrument, originating book and exact purchase can restore a range.
  const rangeKey = t => {
    const key = t?.instrument || t?.key, fill = secs(t?.t_in ?? t?.fill);
    return txt(key) && txt(t.src) && fill > 1e9 ? JSON.stringify([key, t.src, fill]) : null;
  };
  function ranges(storage) {
    const prefix = 'apex.observedRanges.v1';
    let store = storage, dirty = false, saved = -Infinity, active = null;
    const cache = new Map();
    function valid(r) {
      return r && num(r.from) && num(r.at) && r.from <= r.at && num(r.low) && num(r.high) && r.low >= -100 && r.low <= r.high && r.high <= 100 &&
        [r.highAt, r.lowAt].every(x => num(x) && x >= r.from && x <= r.at);
    }
    try {
      if (store === undefined) store = root.localStorage;
      const rows = JSON.parse(store?.getItem(prefix) || '[]');
      if (Array.isArray(rows)) for (const item of rows.slice(-48)) {
        if (Array.isArray(item) && txt(item[0]) && valid(item[1])) cache.set(item[0], item[1]);
      }
    } catch { /* browser storage unavailable */ }
    const save = () => {
      if (!dirty || !store) return;
      try { store.setItem(prefix, JSON.stringify([...cache])); dirty = false; } catch { /* session only */ }
    };
    function get(t) {
      const row = cache.get(rangeKey(t)), fill = secs(t?.t_in ?? t?.fill), end = secs(t?.t_out);
      if (!row || row.at > 4e10 || row.from < fill || row.at > (end ?? Infinity) || isoDay(row.at) !== isoDay(fill)) return null;
      return { high: row.high, low: row.low, highAt: clock(row.highAt), lowAt: clock(row.lowAt), from: clock(row.from),
        priceHigh: num(row.priceHigh) ? row.priceHigh : null, priceLow: num(row.priceLow) ? row.priceLow : null };
    }
    function track(t, line, now, reading) {
      const k = rangeKey(t), fill = secs(t?.t_in ?? t?.fill), end = secs(t?.t_out);
      if (k !== active || t?.t_out && dirty) { save(); saved = -Infinity; active = k; }
      if (!k) return null;
      let r = cache.get(k);
      // Recover an existing chart from the previous UI only if it matches this purchase.
      if (!r && line?.start && line.hi && line.lo && line.start.at >= fill && line.at <= (end ?? Infinity) && Math.abs(line.tin - fill) < .001) {
        const old = { from: line.start.at, high: line.hi.v, highAt: line.hi.at, low: line.lo.v, lowAt: line.lo.at, at: line.at };
        if (valid(old)) { r = old; dirty = true; }
      }
      if (reading && reading.at >= fill && reading.at >= (r?.at ?? fill) && num(reading.v) && Math.abs(reading.v) <= 100) {
        const { at, v } = reading;
        if (!r) { r = { from: at, high: v, low: v, highAt: at, lowAt: at, at }; dirty = true; }
        if (v > r.high) { r.high = v; r.highAt = at; dirty = true; }
        if (v < r.low) { r.low = v; r.lowAt = at; dirty = true; }
        r.at = at;
      }
      if (r && !t.t_out) {
        if (num(t.premiumHigh) && t.premiumHigh > (r.priceHigh ?? 0)) { r.priceHigh = t.premiumHigh; dirty = true; }
        if (num(t.premiumLow) && t.premiumLow > 0 && t.premiumLow < (r.priceLow ?? Infinity)) { r.priceLow = t.premiumLow; dirty = true; }
      }
      if (r && dirty) {
        cache.set(k, r);
        if (cache.size > 48) cache.delete(cache.keys().next().value);
        if (now - saved >= LIM.save || end) { save(); saved = now; }
      }
      return get(t);
    }
    return { get, track, save };
  }
  let visibleRanges = null;
  const tradeRange = t => visibleRanges?.get(t) || null;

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
    m.time = held ? [num(t?.heldS) ? 'Held ' + span(t.heldS) : '', selling || !num(t?.leavesInS) ? '' : t.leavesInS >= 1 ? (num(c.leavesBy) ? 'leaves by ' + clock(c.leavesBy).slice(0, 5) + ' · in ' : 'leaves in ') + span(t.leavesInS) : 'leaves now'].filter(Boolean).join(' · ') :
      done ? t.receipt?.in && t.receipt?.at ? `Bought ${txt(t.receipt.in).slice(0, 5)} · sold ${txt(t.receipt.at).slice(0, 5)}` : num(t.heldS) ? 'Was held ' + span(t.heldS) : '' : shut ? '' : txt(t?.buysFrom) ? 'Buys from ' + txt(t.buysFrom) : t?.buysOpen === false ? 'Not buying now' : txt(t?.buysUntil) ? 'Buys until ' + txt(t.buysUntil) : '';
    m.near = held && t?.near === 'stop' ? locked(t) ? 'lock' : 'stop' : held && t?.near === 'target' ? 'target' : '';
    // What happens there, and at which price. A Nifty level is named as one: the option's price at it is only an estimate.
    const exit = !m.near ? '' : m.near === 'target' ? num(t.target) ? (onNifty(t) ? 'NIFTY ' : '') + px(t.target) : num(t.targetNifty) ? 'NIFTY ' + px(t.targetNifty) : '' : !num(t.stop) ? '' : onNifty(t) ? 'NIFTY ' + px(t.stop) : t.stopEst && num(t.stopNifty) ? 'NIFTY ' + px(t.stopNifty) : px(t.stop);
    m.nearText = !m.near ? '' : { stop: '⚠ NEAR STOP', lock: '◆ NEAR FLOOR', target: '◎ NEAR TARGET' }[m.near] + (exit ? ' · TRIGGER ' + exit : '');

    // ---- the score: this option's own, or the last one of this purchase, or nothing
    let s = null, sAge = null, dated = false;
    const mine = !v ? false : held ? !t ? !!v.held : !!v.held && same(v, t) : wait ? !v.held && same({ ...v, fill: null }, { ...t, fill: null }) : !done && !shut && !v.held;
    if (mine && num(v.total)) { s = v; sAge = num(c.vAge) ? c.vAge : 0; }
    else if ((held || done) && c.kept) { s = c.kept; dated = true; }
    const vs = pre || !v0 ? 'waiting' : state(v0.state), hard = !!s && !done && (dated || sAge > LIM.old || vs === 'old' || vs === 'failed'), paused = !!s && !done && !hard && vs === 'paused';
    const aged = !!s && !done && !hard && sAge >= LIM.tag;
    // The current clock can keep moving while the quote guard pauses the score.
    m.lastScore = !!s && (paused || hard || aged);
    if (m.lastScore && st === 'flat' && leg(o)) m.lots = 'last candidate';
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
        const last = Math.round(own ? r.points : was.p) + 0;
        // Excluded history keeps its sign and age, without a live directional arrow.
        out.previous = last; out.text = 'Last ' + sg(last); out.hollow = hard; out.wait = !hard;
        out.hint = 'Excluded' + (a2 >= 1 ? ' · ' + ago(a2) : '');
        out.sub = 'waiting' + (a2 >= 1 ? ' · ' + ago(a2) : '');
      } else out.sub = shut && !done ? '' : !held && !done && !blank && HELD_ONLY.has(id) ? 'after the buy' : done ? s ? 'no answer' : '' : rs1 === 'none' ? 'not now' : rs1 === 'failed' ? 'not working' : '';      // no answer yet, or no total kept: the dash. It is said once, under the word of the total
      if (!inTotal && !hard && !done && num(r?.waitS)) out.sub = 'ready in ' + Math.max(1, Math.round(r.waitS)) + ' s';
      out.points = inTotal ? r.points : null;
      const neutral = inTotal && r.points === 0, rounded = neutral && num(r.value) && r.value !== 0;
      const meaning = ['Levels, stocks, flow', 'Premium outlook', 'Index pressure', 'Session trend', 'Book comparison',
        'Call vs put', 'Premium strength', 'Prior loss rates', 'Nifty outlook'][i];
      out.hint = num(out.previous) ? (num(r?.waitS) && !hard ? 'Excluded · ' + out.sub : out.hint) :
        out.sub || (rounded ? (r.value > 0 ? 'Slightly for' : 'Slightly against') : txt(r?.hint)) ||
        (neutral ? 'Neutral' : inTotal ? meaning : !held && HELD_ONLY.has(id) ? 'After the buy' : 'Awaiting data');
      out.say = [inTotal ? rounded ? 'Weak ' + (r.value > 0 ? 'support' : 'opposition') + ' rounded to zero points.' :
        neutral ? 'Neutral reading. Counts as zero.' : sg(r.points) + ' points in the total.' :
        out.wait ? 'Previous reading. Excluded until it updates.' : 'Excluded from the total.',
        txt(r?.say) || meaning, out.sub].filter(Boolean).join(' ');
      return out;
    });

    // ---- the money
    const ts = !t ? 'waiting' : state(t.state), tAge = num(c.tAge) ? c.tAge : null, tHard = !!t && held && (ts === 'old' || tAge > LIM.old), tGone = held && !!t && tAge == null, tTag = held && !tHard && tAge >= LIM.tag ? ago(tAge) + ' old' : '';
    const M = m.money = { label: '', text: DASH, tone: 'none', hollow: tHard, tag: tHard ? 'OLD ' + clock(c.now - tAge) : tGone ? 'age unknown' : tTag, a: '', b: '', c: '', aTone: '' };
    const show = v1 => { if (num(v1)) { M.text = rs(v1); M.tone = Math.round(v1) > 0 ? 'for' : Math.round(v1) < 0 ? 'against' : 'even'; } };
    // Bid proceeds are independent of the last print. Only a matched fresh
    // whole-quantity bid can drive the sale line and the live stop rail.
    const net = held && mine ? saleStatus(t,v.sale,ts==='live' && tAge!=null && tAge<=LIM.tag && num(t?.now)).net : null;
    if (held) {
      M.label = 'RESULT NOW'; M.tip = 'After the charge of buying. The charge of selling comes on top: the line “If sold now” has both.'; show(t?.netRs);
      M.a = num(t?.netPct) ? sg(+t.netPct.toFixed(1)) + ' %' : ''; M.aTone = tHard ? 'none' : M.tone; M.b = best(t);
      const q = mine ? v.sale : null, k = mine ? v.cost : null;
      M.c = net != null ? `If sold now, after charges ${q.est || q['+est'] ? 'about ' : ''}${rs(net)}${num(q.units) && num(q.of) && q.units < q.of ? ` · bids for ${inr.format(q.units)} of ${inr.format(q.of)}` : ''}` : q && num(q.units) && num(q.of) && q.units >= q.of ? 'If sold now: not known yet' : q && num(q.units) && num(q.of) ? `Bids seen take only ${inr.format(q.units)} of ${inr.format(q.of)}` : 'If sold now: waiting for bids';
      if (net == null && num(q?.full?.net) && q.of===t?.units) M.c = 'Last full bid ' + rs(q.full.net) + ' · ' + clock(q.full.at) + ' · no live estimate';
      else if (q && num(q.ageMs) && q.ageMs > 1000 * LIM.bids) M.c = 'No current full bid · ' + ago(q.ageMs / 1000) + ' old';
      M.fees = 'Charges in and out ' + (num(k?.rs) ? '₹' + inr.format(Math.round(Math.abs(k.rs))) : 'not known yet');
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
    m.skips = { none: blank ? DASH : 'None', count: num(t?.skippedN) ? t.skippedN : list2.length, rows: !pre && !list2.length && txt(t?.why) && t.buysOpen === false ? [{ head: 'Not buying now', why: txt(t.why) }] : list2.slice(0, 2).map(k => ({ head: [typeof k.at === 'number' ? clock(secs(k.at)).slice(0, 5) : txt(k.at).slice(0, 5), short(k.src), leg(k) || side(k.side)].filter(Boolean).join(' '), why: txt(k.why) })) };
    m.pane = held || done ? 'line' : 'skips'; m.final = done;
    const o2 = !held && !done && !shut && c.other && (!wait || c.other.of === m.leg) ? c.other : null, o3 = o2 && o2.age >= LIM.tag;
    m.other = o2 && !early ? { leg: leg(o2), text: (o3 ? '' : { for: '▲ ', split: '◆ ', against: '▼ ' }[o2.tone] || '') + txt(o2.shown), more: o3 ? ago(o2.age) + ' old' : txt(o2.word), tone: o3 ? 'none' : o2.tone } : { leg: '', text: DASH, more: shut || early ? '' : 'waiting', tone: 'none' };
    const receipt = t?.receipt && (done || st === 'flat');
    // 29 Dec: a held trade's highest and lowest price, floor and lock stand on the price board (m.board), no longer in this line
    // A receipt reports the fill and high print separately. Do not value the
    // entire order at that print using the fee paid on a different sale.
    m.foot = receipt ? [txt(t.receipt.text), printHigh(t.receipt),
      num(t.receipt.paperExit) ? 'Paper exit ' + rup(t.receipt.paperExit) : ''].filter(Boolean).join(' · ') : '';
    m.footMore = receipt ? [txt(t.receipt.detail), printHigh(t.receipt) ?
      'The highest observed premium does not prove that bids covered the full order at that price.' : ''].filter(Boolean).join(' · ') : '';
    m.small = small(pre ? null : v0, t, held, done, shut, m.leg, blank, c.vAge);      // the levels and the market stay while the total waits
    const event = mine && held && vs === 'live' && !hard && !paused && ts === 'live' && c.vAge <= 5 && tAge != null && tAge <= 5 ? v.stockEvent : null;
    m.event = event && num(event.at) && num(event.ageMs) && num(secs(t?.fill)) && event.at >= secs(t.fill) &&
      num(event.validUntil) && event.validUntil >= c.wall && ['for', 'against'].includes(event.tone) ? event : null;
    m.stockWait = mine && ts === 'live' && vs === 'live' && c.vAge <= 5 && num(v?.stocks?.ageMs) && v.stocks.ageMs <= 10000 ?
      txt(v.stocks.line) || 'No material move reported' : 'Waiting for fresh stock data';
    // A peer comparison has its own publication time, independent of the
    // score's history. Do not show a previous purchase on a newer quote.
    const peers = held && mine && v?.peers;
    m.peers = peers && ts === 'live' && num(tAge) && tAge <= 5 && num(peers.at) && num(c.wall) &&
      peers.at <= c.wall + 1 && c.wall - peers.at <= 5 && num(t?.fill) && peers.at >= t.fill &&
      peers.purchase === t.key && peers.fill === t.fill && peers.src === t.src &&
      num(peers.units) && peers.units > 0 && peers.units === t.units && peers.key === t.instrument &&
      t.instrument === ['NIFTY','OPT',t.expiry,t.strike,t.side].join('|') &&
      Array.isArray(peers.rows) && peers.rows.length > 0 && peers.rows.length <= 4 ? peers : null;
    m.odds = held ? odds(t, c.wall, tAge) : null;
    m.printAt = held && num(t?.at) ? (tTag || ts !== 'live' ? 'Last seen ' : 'Price update ') + clock(secs(t.at)) +
      (num(t.ageMs) ? ' · sample age at update ' + Math.round(t.ageMs) + ' ms' : '') : 'Waiting for price';
    m.proof = 'Score points · + supports · − opposes · 0 adds nothing · – excluded';
    // ---- the header light: the worse of the two
    const bad = tHard || hard || pre && tAge > LIM.old, pause = held && (ts === 'paused' || paused) || !held && vs === 'paused' && !done && !shut;
    m.fresh = shut || done ? 'Final' : bad ? 'OLD' : pause && !early ? 'PAUSED' : blank || early && !pre && vs !== 'live' ? 'WAITING' : tGone ? 'AGE UNKNOWN' : aged || tTag ? ago(Math.max(aged ? sAge : 0, tTag ? tAge : 0)) + ' old' : 'Live';
    m.freshTone = shut || done ? 'done' : m.fresh === 'Live' ? 'live' : 'old';
    // ---- said aloud only when one of these words changes, never with the figures
    m.say = [m.own.slice(2).toLowerCase(), m.name, held || wait || done ? m.leg : '', s && !hard && !paused && !done && !selling && txt(s.word) ? txt(s.word).toLowerCase() : hard ? 'score is old' : paused ? 'score is paused' : '', m.near ? 'near the ' + (m.near === 'lock' ? 'floor trigger' : m.near) : ''].filter(Boolean).join(', ');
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
      !held ? { label: 'LAST TRADE', text: r && num(r.rs) ? rs(r.rs) : blank ? 'Waiting' : 'None yet today', more: r ? leg(r) + (num(r.pct) ? ' · ' + sg(+r.pct.toFixed(1)) + '%' : '') : '', tone: sign(r?.rs), tip: r ? txt(r.text) + ' · ' + txt(r.detail) : '' } : { label: 'BOOKED TODAY' + dayBack(t).replace('Day best', ' · BEST'), text: day1, more: won(t), tone: sign(t?.today?.rs), tip: dayBack(t) ? `Closed trades only, after charges. The best total was at ${txt(t.dayBestAt).slice(0, 5)}. The trade held now is not in it.` : '' },
      { label: 'FUTURES LEVELS' + (num(lv?.price) && !over ? ' · NOW ' + inr.format(Math.round(lv.price)) : ''), text: over ? 'Market reading ended' : room || (lv ? 'No level near' : 'Waiting for the levels'), more: over ? '' : age.slice(3), tone: '', tip: txt(lv?.line) },
      { label: 'MARKET' + (v?.stocks?.line && !over && leg(v) && leg(v) !== on ? ' FOR ' + leg(v) : '') + stale, text: over ? 'Market reading ended' : stock || 'Waiting for the stocks', more: two ? '' : orders + (!stale && num(vAge) && vAge >= LIM.say && orders && !/^Waiting/.test(orders) ? ' · ' + ago(vAge) + ' old' : ''), long, tone: '', tip: [stock, two && orders].filter(Boolean).join(' · ') }];
  }
  // Doc 195: two facts, two places. This trade gave back so much of its own best; the day gave back so much of its best closed total.
  // Nobody can give back more than the best: from there on it is ALL, and the big figure shows the loss.
  // Shapes, not words: at 1280 and 1366 wide a longer line would be cut off.
  const fell = (back, top) => Math.round(back) >= Math.round(top) ? 'ALL' : rs(back).replace('+', '');
  const printHigh = r => num(r?.printHigh) && r.printHigh > 0 ? 'High print ' + rup(r.printHigh) : '';
  const best = t => t?.receipt ? printHigh(t.receipt) : !num(t?.bestRs) ? '' : 'best ' + rs(t.bestRs) + (num(t.tradeBackRs) && Math.round(t.tradeBackRs) > 0 ? ` ▼ ${fell(t.tradeBackRs, t.bestRs)}` : '');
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
    const lock = locked(t), stop = num(t.stop) ? `${lock && t.stopKind === 'floor' ? 'FLOOR TRIGGER' : 'STOP'} ${t.stopEst ? 'about ' : ''}${kind}${px(t.stop)}${t.stopEst && num(t.stopNifty) ? ' · NIFTY ' + px(t.stopNifty) : ''}${num(stopRs) && !index && !t.stopEst ? ' · ' + rs(stopRs) : ''}` : 'STOP not set yet';
    const out = { index, marks: [], left: lock ? '' : stop,
      right: num(t.target) ? `TARGET ${kind}${px(t.target)}` : num(t.targetNifty) ? `TARGET NIFTY ${px(t.targetNifty)}${num(t.niftyToTarget) ? t.niftyToTarget > 0 ? ' · ' + (t.niftyToTarget < 1 ? niftyGap(t.niftyToTarget) : away(t.niftyToTarget)) : ' · reached' : ''}` : 'NO FIXED TARGET', now: null, nowText: num(t.now) ? 'NOW ' + px(t.now) : 'NOW ' + DASH };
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
<div class="lc-support" id="liveSupport" role="group" aria-label="Do Side watch and pin risk support this trade"></div>
<div class="lc-peers" aria-label="Other books in the same conductor">
  <small>Conductor peers</small><span class="lc-peer0"></span><span class="lc-peer1"></span><span class="lc-peer2"></span><span class="lc-peer3"></span><small class="lc-peerNote"></small>
</div>
<section class="lc-prices" aria-label="Prices of the open trade">
  <ul class="lc-board">${'<li><small></small><p><b></b><em></em></p><span></span></li>'.repeat(8)}</ul>
  <div class="lc-hit">
    <div class="lc-hitMain"><small>STOP TO TARGET</small><b class="lc-hitNum"></b><span class="lc-hitTag"></span></div>
    <div class="lc-hitDial"><div class="lc-hitBar" aria-hidden="true"><i class="lc-hitFill"></i><i class="lc-hitPin"></i></div><div class="lc-hitEnds" aria-hidden="true"><span>STOP</span><span>TARGET</span></div><span class="lc-hitBasis"></span></div>
    <div class="lc-odds"><span class="lc-race"></span><small class="lc-outcome"></small><div><b class="lc-rate"></b><span class="lc-sample"></span></div><div class="lc-oddsBar" aria-hidden="true"><i class="lc-oddsBand"></i><u class="lc-oddsPin"></u></div><span class="lc-basis"></span></div>
  </div>
</section>
<div class="lc-brief">
  <div class="lc-news"><small>What changed</small><strong class="lc-title"></strong><span class="lc-reason"></span></div>
  <div class="lc-topVotes"><small>Strongest score drivers</small><strong class="lc-favour"></strong><strong class="lc-oppose"></strong></div>
  <div class="lc-check"><small>What to watch</small><strong class="lc-guard"></strong><span class="lc-guardMore"></span></div>
</div>
<div class="lc-body">
<div class="lc-score"><div class="lc-cap"><small class="lc-scorelabel">TOTAL SCORE</small><span class="lc-sum"><b class="lc-plus"></b><i>−</i><b class="lc-minus"></b><i>=</i></span></div>
<div class="lc-big"><b class="lc-total"></b><div class="lc-says"><span class="lc-word"><i aria-hidden="true"></i><span class="lc-wtext"></span><span class="lc-alt"></span></span><span class="lc-count"></span><span class="lc-note"></span></div></div>
<div class="lc-scale" aria-hidden="true"><s></s><s></s><u></u><div class="lc-at"><i></i></div></div><div class="lc-ends" aria-hidden="true"><span>−100</span><span>0</span><span>+100</span></div></div>
<div class="lc-mid"><div class="lc-trail"></div><div class="lc-skips"><small>THE OTHER SIDE</small><div class="lc-other"><b></b><strong></strong><span></span></div><small class="lc-skhead"></small>${'<p><b></b><span></span></p>'.repeat(2)}</div></div>
<div class="lc-money"><div class="lc-cap"><small class="lc-mlabel"></small><span class="lc-mtag"></span></div><b class="lc-rs"></b><span class="lc-estimate"></span><div class="lc-back"><div><b class="lc-peak"></b><b class="lc-surrendered"></b></div><u aria-hidden="true"><i class="lc-retained"></i></u></div><div class="lc-pct"><b class="lc-ma"></b><span class="lc-mb"></span></div><span class="lc-mc"></span><span class="lc-md"></span></div>
</div>
<div class="lc-low"><div class="lc-rail"><div class="lc-now"><b></b></div><div class="lc-bar" aria-hidden="true"><u></u><div class="lc-mk"><i></i></div><div class="lc-mk"><i></i></div><div class="lc-mk lc-even"><i></i></div><div class="lc-mk lc-mnow"><i></i></div></div>
<div class="lc-labels"><span class="lc-stop"></span><span class="lc-l"></span><span class="lc-l"></span><span class="lc-target"></span></div></div>
<div class="lc-waits">${'<p><b></b><em></em><span></span></p>'.repeat(2)}</div></div>
<section class="lc-focus" aria-label="Held contract">
  <div class="lc-range"><small class="lc-period"></small>
    <div><span>High</span><b class="lc-high"></b><time class="lc-highAt"></time></div>
    <div><span>Low</span><b class="lc-minimum"></b><time class="lc-lowAt"></time></div>
  </div>
  <div class="lc-driver"><small class="lc-stockLabel"></small><strong class="lc-alert" role="status"></strong><span class="lc-eventTime"></span><span class="lc-earlier"></span><span class="lc-stockFor"></span><span class="lc-stockVs"></span><span class="lc-stockScope"></span></div>
</section>
<div class="lc-foot"><span class="lc-receipt"></span></div>
</div>`;
  const TILES = `<div class="lt-controls"><span class="lc-proof"></span><button type="button" class="lt-toggle" aria-expanded="false" aria-controls="ltMatrix">Explain all 9</button></div><ul class="lc-tiles" aria-label="The nine answers behind the total">${NINE.map(([, name]) => '<li><span class="lt-name"></span><b></b><u aria-hidden="true"><i></i></u><small></small><button type="button" aria-label="Explain ' + name + '" aria-expanded="false" aria-controls="ltDetails"></button></li>').join('')}</ul><div id="ltDetails" class="lt-details" hidden></div><div id="ltMatrix" hidden class="lt-matrix">${NINE.map(()=>'<div><strong></strong><b></b><span></span></div>').join('')}</div>`;
  const SMALL = '<div class="lc-small">' + '<div><small></small><b></b><span></span></div>'.repeat(3) + '</div>';

  // tileHost, smallHost: the page's own boxes; without them everything stands inside the card's box.
  function mount(host, opt = {}, tileHost = null, smallHost = null) {
    host.innerHTML = HTML + (tileHost ? '' : TILES) + (smallHost ? '' : SMALL); if (tileHost) tileHost.innerHTML = TILES; if (smallHost) smallHost.innerHTML = SMALL;
    const g = q => host.querySelector(q), all = q => [...host.querySelectorAll(q)];
    // Every write is skipped when nothing changed, so an unchanged publication costs no page layout.
    const put = (e, s) => { if (e._t !== s) { e._t = s; e.textContent = s; } }, cls = (e, s) => { if (e._c !== s) { e._c = s; e.className = s; } };
    const css = (e, k, s) => { const q = '_' + k; if (e[q] !== s) { e[q] = s; e.style[k] = s; } }, data = (e, k, s) => { const q = '_d' + k; if (e[q] !== s) { e[q] = s; e.dataset[k] = s; } }, tip = (e, s) => { if (e._h !== s) { e._h = s; e.title = s; } };
    const N = Object.fromEntries('sr name own fresh freshw leg lots near time sum plus minus total word wtext alt count note at skhead mlabel mtag rs ma mb mc md stop target receipt proof scorelabel'.split(' ').map(q => [q, g('.lc-' + q)]));
    const card = g('.lc'), fill = g('.lc-scale u'), skips = all('.lc-skips p').map(p => [...p.children]), other = [...g('.lc-other').children], waits = all('.lc-waits p').map(p => [p, ...p.children]);
    const nowMark = g('.lc-mnow'), evenMark = g('.lc-even'), marks = all('.lc-mk').slice(0, 2), labels = all('.lc-l'), nowText = g('.lc-now b'), done = g('.lc-bar u'), tiles = [...(tileHost || host).querySelectorAll('.lc-tiles li')].map(li => [li, ...li.children]);
    const smalls = [...(smallHost || host).querySelectorAll('.lc-small > div')].map(e => [e, ...e.children]), icon = g('.lc-word i');
    const cells = Object.fromEntries('outcome rate sample basis race period high highAt minimum lowAt stockLabel alert eventTime earlier driver peerNote'.split(' ').map(k => [k, g('.lc-' + k)]));
    const peerCells = [0,1,2,3].map(i => g('.lc-peer' + i));
    const detail = (tileHost || host).querySelector('.lt-details');
    N.proof = (tileHost || host).querySelector(".lc-proof");
    const picking = tileHost || host;
    const price = all('.lc-board li').map(li => [li, li.children[0], ...li.children[1].children, li.children[2]]);
    const H = Object.fromEntries('hitNum hitTag hitBar hitFill hitPin hitBasis'.split(' ').map(k => [k, g('.lc-' + k)]));
    function drawTile([li, label, fig, tag, sub], q, title) {
      data(li, 'k', q ? q.k : ''); put(label, q ? q.label : ''); put(fig, q ? q.text : ''); put(tag, q ? q.tag : ''); put(sub, q ? q.sub : '');
      cls(fig, 't-' + (q?.tone || '')); cls(tag, 't-' + (q?.tone || '')); tip(li, title);
    }
    // No layout reads, new elements, score calculation or storage access on a print.
    function drawQuote(t, now, bid, ask, at) {
      const q = nowTile(t.paid > 0 ? t.paid : null, now, bid, ask, true, at / 1000);
      const title = 'Price update ' + clock(at / 1000) + ' · sample age at update ' + Math.max(0, Math.round(Date.now() - at)) + ' ms';
      drawTile(price[1], q, title);
      return { key: t.key, at, tile: q, title };
    }
    function drawPrices(m) {
      const bd = m.board, h = m.hit;
      price.forEach((tile, i) => {
        const q = bd?.[i];
        drawTile(tile, q, q?.k === 'now' ? m.printAt || '' : q?.k === 'paid' ? m.paidTip || '' : '');
      });
      const on = num(h?.value);
      put(H.hitNum, h ? h.text : ''); put(H.hitTag, h ? h.tag : ''); put(H.hitBasis, h ? h.basis : ''); put(cells.race, h ? h.entry : '');
      data(H.hitBar, 'shown', on ? 'yes' : 'no'); css(H.hitFill, 'width', on ? h.value + '%' : '0%'); css(H.hitPin, 'left', on ? h.value + '%' : '0%');
      tip(H.hitBar, on ? 'Price position between stop and target. This measures distance only.' : '');
    }
    const toggle = picking.querySelector('.lt-toggle'), matrix = picking.querySelector('.lt-matrix');
    const explanations = [...matrix.children].map(n=>[n,...n.children]);
    const openAll = on => {
      toggle.setAttribute('aria-expanded', String(on)); matrix.hidden = !on;
      put(toggle, on ? 'Hide explanations' : 'Explain all 9');
      if (on && last) explainMatrix(last);
    };
    function explainMatrix(m) {
      m.tiles.forEach((q,i)=>{
        const [item, name, value, why] = explanations[i];
        data(item, 'tone', q.wait || q.hollow || q.points == null ? 'none' : q.tone);
        put(name,q.name); put(value, q.points == null ? 'Excluded' : q.points === 0 ? '0 points' : sg(q.points) + ' pts');
        put(why, q.say);
      });
    }
    toggle.addEventListener('click',()=>{ explain(-1); openAll(matrix.hidden); });
    toggle.addEventListener('keydown',e=>{ if (e.key === 'Escape') openAll(false); });
    const B = Object.fromEntries('news title reason favour oppose check guard guardMore stockFor stockVs stockScope oddsBar oddsBand oddsPin estimate back retained peak surrendered'.split(' ').map(k=>[k,g('.lc-'+k)]));
    function drawBrief(m) {
      const b = m.brief || {};
      put(B.title,b.headline || ''); put(B.reason,b.change || '');
      data(B.news,'tone',b.tone || ''); data(B.check,'tone',b.riskTone || '');
      put(B.favour, b.for || 'No current comparison'); put(B.oppose,b.against || '');
      put(B.guard,b.guard || ''); put(B.guardMore,b.guardMore || '');
      const a = m.odds, d = m.drivers;
      put(B.stockFor,d?.positive || ''); put(B.stockVs,d?.negative || '');
      put(B.stockScope,d?.coverage || '');
      const valid = num(a?.rate);
      data(B.oddsBar,'shown',valid ? 'yes' : 'no');
      if (valid) {
        css(B.oddsPin,'left',a.rate + '%');
        css(B.oddsBand,'left',(a.low ?? a.rate) + '%');
        css(B.oddsBand,'width',num(a.low) && num(a.high) ? (a.high-a.low) + '%' : '0%');
      }
      drawBack(m.cash);
      if (!matrix.hidden) explainMatrix(m);
    }
    function drawBack(cash) {
      put(B.estimate,cash?.a || ''); put(B.peak,cash?.peak || ''); put(B.surrendered,cash?.lost || '');
      tip(B.back, 'Peak and giveback use last traded prices before the exit fee. Green shows what remains of the peak gain. Amber shows the part given back.');
      data(B.back,'priced',num(cash?.fraction) ? 'yes' : 'no');
      css(B.retained,'width', Math.round((cash?.fraction ?? 0)*100)+'%');
    }
    let selected = -1;
    function explain(i) {
      if (i >= 0 && !matrix.hidden) openAll(false);
      if (i !== selected && selected >= 0) tiles[selected][5].setAttribute('aria-expanded', 'false');
      if (i !== selected) {
        selected = i; detail.hidden = i < 0;
        if (i >= 0) tiles[i][5].setAttribute('aria-expanded', 'true');
      }
      if (i >= 0 && last) {
        const tile = last.tiles[i];
        put(detail, tile.name + ' · ' + tile.text + '   ' + tile.say + ' These are signed points toward the market score, not win odds.');
      }
    }
    tiles.forEach((row, i) => {
      row[5].addEventListener('click', () => explain(selected === i ? -1 : i));
      row[5].addEventListener('keydown', e => { if (e.key === 'Escape') explain(-1); });
    });
    function focus(m) {
      const a = m.odds, e = m.event, r = m.range;
      data(card, 'receipt', m.lastRange ? 'range' : '');
      peerCells.forEach((cell, i) => {
        const row = m.peers?.rows[i];
        put(cell, row ? row.text : !i && a ? 'Current comparison unavailable' : '');
        data(cell, 'tone', row?.tone || 'unavailable');
      });
      put(cells.peerNote, !a ? '' : (m.peers ? clock(m.peers.at) + ' IST · ' +
        (m.peers.declared ? '' : 'List unconfirmed · ') : '') + 'Positions only · no extra score');
      put(cells.earlier, m.earlier || '');
      if (a) {
        put(cells.outcome, a.label); put(cells.rate, a.value); put(cells.sample, a.why);
        put(cells.basis, a.note);
        put(cells.stockLabel, e?.kind === 'change' ? 'Stock reversal' : e ? 'Leading stock' : 'Nifty stocks');
        put(cells.alert, e ? e.line : m.stockWait); tip(cells.driver, e ? txt(e.detail) : '');
        put(cells.eventTime, e ? clock(e.at) + ' IST · ' + (e.tone === 'for' ? 'Supports trade' : 'Opposes trade') : '');
        data(cells.driver, 'tone', e?.tone || '');
      } else {
        for (const k of ['outcome','rate','sample','basis','stockLabel','alert','eventTime']) put(cells[k], '');
        tip(cells.driver, ''); data(cells.driver, 'tone', '');
      }
      put(cells.period, m.lastRange || (r ? 'Trade score · seen from ' + r.from : 'Trade score · awaiting data'));
      put(cells.high, r ? sg(r.high) : DASH); put(cells.minimum, r ? sg(r.low) : DASH);
      put(cells.highAt, r?.highAt || ''); put(cells.lowAt, r?.lowAt || '');
    }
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
    function drawAmount(M) {
      put(N.mlabel, M.label); tip(N.rs, M.tip || ''); put(N.mtag, M.tag); put(N.rs, M.text);
      cls(N.rs, 'lc-rs t-' + M.tone + (M.hollow ? ' hollow' : ''));
    }
    function drawMark(t,sale) {
      if (!sale) { put(N.mc,lastPriceLine(t,true)); return null; }
      const cash=saleDisplay(t,sale,last?.money||{},true),tile=soldTile(t,cash);
      drawAmount(cash);drawBack(cash);
      put(N.mc,cash.b);put(N.md,cash.cost);
      drawTile(price[price.length-1],tile,'');
      return {cash,tile};
    }
    function drawMarket(m) {
      last = m;
      const M = m.cash || m.money;
      drawAmount(M);
      put(N.ma, m.cash ? '' : M.a); cls(N.ma, 'lc-ma t-' + (M.aTone || ''));
      put(N.mb, m.cash ? '' : M.b); tip(N.mb, /▼/.test(M.b) ? 'This trade only: its best, and how much of that is gone.' : '');
      put(N.mc, m.cash ? M.b : M.c); put(N.md, m.cash ? M.cost : M.d || '');
      drawBrief(m);
      drawPrices(m);
      drawRail(m);
    }
    function draw(m, line, now = 0) {
      last = m;
      data(card, 'status', m.status); data(card, 'near', m.near); data(card, 'pane', m.pane); data(card, 'low', m.rail ? 'rail' : 'waits'); data(card, 'shows', m.shows); data(card, 'waiting', m.waiting);
      put(N.name, m.name); tip(N.name, m.what); put(N.own, m.own); put(N.freshw, m.fresh); data(N.fresh, 'tone', m.freshTone);
      put(N.leg, m.leg); cls(N.leg, 'lc-leg' + (m.dashed ? ' off' : '') + (m.side ? ' ' + m.side.toLowerCase() : '')); put(N.lots, m.lots); put(N.time, m.time);
      put(N.near, m.nearText);
      put(N.scorelabel, m.status === 'closed' ? 'FINAL SCORE' : m.lastScore ? 'LAST SCORE' : m.status === 'flat' ? 'MARKET SCORE' : 'TOTAL SCORE');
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
      drawMarket(m);
      waits.forEach(([p, a, e, b], i) => { const w = m.waits[i]; put(a, w ? w.name : ''); put(e, w ? w.side : ''); cls(e, w ? w.side.toLowerCase() : ''); put(b, w ? w.text : i || m.rail ? '' : m.status === 'closed' ? 'No buying until the next session' : 'Waiting for the two live books'); tip(p, w ? w.text : ''); cls(p, w ? w.used ? 'used' : w.points != null && w.points <= 10 ? 'close' : '' : 'none'); });
      focus(m);
      put(N.receipt, m.foot); tip(N.receipt, m.footMore); put(N.proof, m.proof);
      m.tiles.forEach((q, i) => { const [li, n, b, , sm] = tiles[i], bar = tiles[i][3].firstElementChild; cls(li, 'k-' + (q.wait ? 'wait' : q.tone) + (q.hollow ? ' hollow' : q.low && !q.wait ? ' low' : '')); put(n, q.name); put(b, q.text); put(sm, q.hint); tip(li, q.say || ''); css(bar, 'transform', `scaleX(${q.bar.toFixed(3)})`); });
      if (selected >= 0) explain(selected);
      m.small.forEach((q, i) => { const [e, a, b, s] = smalls[i]; put(a, q.label); put(b, q.text); cls(b, q.long ? 'lc-two' : q.tone ? 't-' + q.tone : ''); put(s, q.more); tip(e, q.tip); });
      if (m.say !== said && (now - saidAt >= LIM.say || m.status !== draw.was)) { said = m.say; saidAt = now; draw.was = m.status; put(N.sr, m.say); }
    }
    return { draw, drawQuote, drawMarket, drawMark };
  }

  // ---- what is remembered: the last score of this purchase, for a pause, a reload and the sale -------------------------
  function memory(opt = {}) {
    const store = opt.store === undefined ? (() => { try { return root.localStorage; } catch { return null; } })() : opt.store;
    let kept = null, saved = -1e9;
    const good = (j, key) => !!j && j.key === key && !!j.v && num(j.v.total) && Math.abs(j.v.total) <= 100 && num(j.v.at) && Array.isArray(j.v.rows) && j.v.rows.length <= 12 && j.v.rows.every(r => r && typeof r.id === 'string' && (r.points == null || num(r.points) && Math.abs(r.points) <= 100));
    return {
      keep(key, v, t, now) {
        kept = { key, t: t && { src: t.src, strike: t.strike, side: t.side, expiry: t.expiry, fill: t.fill, lots: t.lots, bestRs: t.bestRs }, v: { total: v.total, shown: v.shown, tone: v.tone, answered: v.answered, possible: v.possible, at: v.at, rows: (v.rows || []).map(r => ({ id: r.id, name: r.name, points: r.points, state: r.state, counted: r.counted, value: r.value, hint: r.hint, say: r.say })) } };
        if (now - saved >= LIM.save) { saved = now; this.save(); }
      },
      save() { if (!kept || !store) return; try { store.setItem(STORE, JSON.stringify(kept)); } catch { /* full or private: memory only */ } },
      trade() { if (kept) return kept.t; if (!store) return null; try { return JSON.parse(store.getItem(STORE) || 'null')?.t || null; } catch { return null; } },
      get(key, read = true) {
        if (kept?.key === key) return kept.v;
        if (!read || !store) return null;
        try { const j = JSON.parse(store.getItem(STORE) || 'null'); if (good(j, key)) { kept = j; return j.v; } } catch { /* damaged: dropped */ }
        return null;
      }
    };
  }

  // One controller: takes both views, feeds the line, keeps the last score, gives the drawing.
  function control(opt = {}) {
    const clock1 = opt.clock || (() => root.performance.now() / 1000), wall = opt.wall || (() => Date.now() / 1000);
    const mem = memory(opt), trail = root.ApexScoreTrail?.create({ store: opt.store, clock: clock1 });
    const archive = ranges(opt.store);
    const compare = comparisons();
    let checkedReceipt = null;
    // The times of the highest and lowest price, as this tab saw them come. A page opened in mid-trade knows the prices, not their times.
    const PX = 'apex.liveCard.prices.v1'; let peak = { key: '' }, peakSaved = -1e9, peakDirty = false;
    const peakSave = () => { if (!peakDirty || !opt.store && opt.store !== undefined) return; try { (opt.store === undefined ? root.localStorage : opt.store)?.setItem(PX, JSON.stringify(peak)); peakDirty = false; } catch { /* memory only */ } };
    function peaks(own, t, x, at, now) {
      if (peak.key !== own) {
        peak = { key: own, hi: null, hiAt: null, lo: null, loAt: null };
        try { const j = JSON.parse((opt.store === undefined ? root.localStorage : opt.store)?.getItem(PX) || 'null'); if (j && j.key === own && [j.hi, j.lo].every(q => q == null || num(q)) && [j.hiAt, j.loAt].every(q => q == null || num(q))) peak = { key: own, hi: j.hi ?? null, hiAt: j.hiAt ?? null, lo: j.lo ?? null, loAt: j.loAt ?? null }; } catch { /* damaged: dropped */ }
      }
      const first = num(t.heldS) && t.heldS <= 10 ? at : null;      // seen from the purchase on: the first price is the purchase itself
      // A burst may span a minute boundary. Preserve the time of the
      // observed extreme instead of dating it to the last print in the frame.
      if (x.high != null && (peak.hi == null || x.high > peak.hi + 1e-9)) {
        peak.hiAt = x.high === t.premiumHigh && num(t.premiumHighAt) ? t.premiumHighAt : peak.hi == null ? first : at;
        peak.hi = x.high; peakDirty = true;
      }
      if (x.low != null && (peak.lo == null || x.low < peak.lo - 1e-9)) {
        peak.loAt = x.low === t.premiumLow && num(t.premiumLowAt) ? t.premiumLowAt : peak.lo == null ? first : at;
        peak.lo = x.low; peakDirty = true;
      }
      if (peakDirty && now - peakSaved >= LIM.save) { peakSaved = now; peakSave(); }
      return { ...x, highAt: num(peak.hiAt) ? clock(peak.hiAt).slice(0, 5) : '', lowAt: num(peak.loAt) ? clock(peak.loAt).slice(0, 5) : '' };
    }
    if (opt.store === undefined) visibleRanges = archive;
    const seen = { v: { at: null, base: 0, got: 0 }, t: { o: null, base: 0, got: 0 } }; let points = { key: '', by: {} }, other = null, first = false, stop = { key: '', rs: null };
    // At most two witnessed reversals, in this tab and this purchase only.
    // Earlier turns are historical context, never a current stock vote.
    let turnKey = null, turn = null, priorTurn = null;
    // The age as given, or the time since this very reading first came, whichever is longer. A frozen view cannot look fresh.
    const ageOf = (s, o, id) => { if (!o) return null; const now = clock1(), a = num(o.ageMs) ? o.ageMs / 1000 : 0; if (id == null || s.at !== id) { s.at = id; s.base = a; s.got = now; } return Math.max(a, s.base + now - s.got); };
    let lastBid = null, priceBase = null;
    // Only the trailing frame of an accepted held quote can use this path.
    // An account publication creates a new today object, even for a repeated
    // fill. A score, stale transition, boundary, or expiry gets the full path.
    function prices(t) {
      const p=priceBase;
      if (!p || !t || t.status!=='held' || t.state!=='live' || t.key!==p.t.key ||
          t.today!==p.t.today || t.near!==p.t.near || t.stop!==p.t.stop || t.target!==p.t.target ||
          t.floor!==p.t.floor || !num(t.now) || !num(t.ageMs) || t.ageMs>3000) return null;
      const now=clock1(), dt=now-p.now;
      if (dt<0 || dt>=.2 || p.until<=wall() || (p.age<=3 && p.age+dt>3)) return null;
      const q=p.bid, bid=root.ApexTrade?.currentSale?.(t.key) ??
        (q && num(q.ageMs)?{...q,ageMs:q.ageMs+1000*dt}:q);
      const cash=saleDisplay(t,bid,p.m.money,true);
      // Preserve every premium extreme, even if the tab closes before the
      // next state. No score samples are created by a quote.
      const range=archive.track(t,null,now,null) || p.m.range;
      const bounds=peaks(p.own,t,extent(t,range),secs(t.at)??wall(),now);
      const m={...p.m,range,cash,board:board(t,p.cost,cash,true,bounds),
        rail:rail(t,p.cost?.even,cash.rs,stop.rs),
        hit:{...reach(t,true),entry:p.m.hit.entry},
        printAt:'Price update '+clock(secs(t.at))+' · sample age at update '+Math.round(t.ageMs)+' ms'};
      m.brief=brief(m,t,p.comp,p.fresh,true,p.age<=3?stop.rs:null);
      return m;
    }
    function step(v, t, priceFrame = false) {
      t = last(t, t?.status === 'closed' ? mem.trade() : null);
      // The trade notice can arrive one paint before the updated score.
      if (t?.status === 'flat' && v?.held) v = null;
      const now = clock1(), vAge = ageOf(seen.v, v, v?.at ?? null), tAge = t && t.ageMs === null && t.status === 'held' ? null : ageOf(seen.t, t, t ? t.at ?? [t.now, t.netRs, t.heldS, t.status].join('|') : null);
      const st = t ? t.status : v?.held ? 'held' : 'flat', live = st === 'held', past = (st === 'sold' || st === 'closed') && !!t?.src, own = live || past ? keyOf(t || v) : null;
      const at = secs(v?.at), mine = live && !!v && v.held && (!t || same(v, t));
      // The first total of the day with enough answers: until it has come the flat card waits (model: early). A tab left open over the night starts anew.
      if (st === 'flat' && /not open yet/.test(txt(t?.why))) first = false; else if (st !== 'flat' || v && !v.held && num(v.total) && enough(v) && (state(v.state) === 'live' || state(v.state) === 'paused' && num(at) && clock(at) >= '09:15')) first = true;
      // Before the first score, storage often contains the *previous* trade.
      // Never parse that score and chart again for every quote. Recheck on
      // an owner change, a state update or the regular age refresh.
      const where = own || leg(v) + '|' + (v?.key ?? '');
      const restore = !priceFrame || points.key !== where;
      const before = own ? mem.get(own, restore) : null;
      if (points.key !== where) points = { key: where, by: {} };
      // Page opened again: a reading that has not answered yet keeps the last answer of this purchase, as old as it really is.
      if (mine && before && num(at) && !points.back) { points.back = true; for (const r of before.rows) if (num(r.points) && r.counted !== false) points.by[r.id] ??= { p: r.points, at: now - Math.max(0, at - before.at) }; }
      const updated = mine && num(v.total) && num(at) && enough(v) && state(v.state) === 'live' && vAge <= 5 &&
        (!num(secs(t?.fill)) || at >= secs(t.fill)) && (!before || at > before.at || at === before.at && (before.total !== v.total || before.answered !== v.answered));
      if (updated) {
        mem.keep(own, { ...v, at }, t, now);
        const tin = bought(t || v, at), by = Object.fromEntries((v.rows || []).map(r => [r.id, r]));
        if (trail && num(tin) && at >= tin && state(v.state) === 'live') trail.push({ key: own, tin, at, total: parse(v.shown) ?? v.total, n: v.answered, of: v.possible, whole: [...HELD_ONLY].every(id => num(by[id]?.points) && by[id].counted !== false) });
      }
      if (v && (mine || !live && !past)) for (const r of v.rows || []) if (num(r.points) && r.counted !== false && state(r.state) === 'live') points.by[r.id] = { p: r.points, at: now - (num(r.ageMs) ? r.ageMs / 1000 : 0) };
      if (own && restore) trail?.load(own);
      // The figure at the stop stands still: counted once for this purchase and this stop price (the charge of selling moves a little with every bid).
      const sk = live && num(t?.stop) ? own + '|' + t.stop.toFixed(2) : ''; if (stop.key !== sk) stop = { key: sk, rs: null };
      if (sk && stop.rs == null && mine && num(v.cost?.sell)) stop.rs = atStop(t, v.cost.sell);
      // Without a trade: the other side of the same strike. A silence of up to a minute leaves it there with its age.
      if (v && !v.held && v.other && leg(v.other)) other = { ...v.other, of: leg(v), at: now }; else if (!v || v.held || other?.of !== leg(v) || now - other.at > LIM.old) other = null;
      // Ages of the stored points and of the trade are counted on this clock; times of day come from the publication or the laptop.
      // Remaining time belongs to this publication. Repainting an old snapshot cannot move the deadline.
      const fill = secs(t?.fill), stamp = num(fill) && num(t?.heldS) ? fill + t.heldS : secs(t?.at);
      const leavesBy = num(t?.deadline) ? t.deadline : num(stamp) && num(t?.leavesInS) ? stamp + t.leavesInS : null;
      const m = model(v, t, { wall: wall(), leavesBy, vAge, tAge, kept: updated ? mem.get(own, false) : before, points: points.by, first, stopRs: stop.rs, names: root.ApexBooks, now, day: isoDay(at ?? secs(t?.at) ?? wall()), other: other && { ...other, age: now - other.at } });
      const turnId = live && num(t?.fill) ? own + '|' + t.units + '|' + (t.key || '') : null;
      if (turnId !== turnKey) { turnKey = turnId; turn = priorTurn = null; }
      const change = m.event?.kind === 'change' && txt(m.event.symbol) ? m.event : null;
      if (turnId && change && (!turn || change.at > turn.at)) {
        priorTurn = turn; turn = { at: change.at, symbol: change.symbol, tone: change.tone };
      }
      const prior = change ? priorTurn : turn;
      if (prior && (!change || prior.at < change.at)) {
        m.earlier = 'Earlier · ' + clock(prior.at) + ' IST · ' + prior.symbol + (prior.tone === 'for' ? ' turned in favour' : ' turned against');
      }
      if (m.money.hollow) m.money.tag = num(secs(t.at)) ? 'OLD ' + clock(secs(t.at)) : tAge == null ? 'OLD' : 'OLD ' + clock(wall() - tAge);
      let line = own && trail ? trail.view(own) : null;
      const rec = t?.receipt, item = live ? t : rec;
      if (rec && !live && !line && trail && rangeKey(rec) && !archive.get(rec)) {
        const expiry = rec.key.split('|')[2], oldKey = keyOf({ ...rec, expiry, fill: rec.t_in });
        // Before this UI the chart key rounded to seconds. Only accept such a chart
        // if its stored full-precision purchase time also matches in archive.track.
        const rounded = [leg(rec), iso(expiry), Math.round(secs(rec.t_in))].join('|');
        if (oldKey !== checkedReceipt) {
          checkedReceipt = oldKey;
          if (!trail.load(oldKey, secs(rec.t_out))) {
            const prior = mem.trade();
            if (prior?.src === rec.src && prior.fill === rec.t_in && leg(prior) === leg(rec) && iso(prior.expiry) === iso(expiry)) {
              const legacy = root.ApexScoreTrail.create({ store: opt.store, clock: clock1 });
              if (legacy.load(rounded, secs(rec.t_out))) line = legacy.view(rounded);
            }
          }
        }
        line ??= trail.view(oldKey);
      }
      const reading = updated ?
        {at, v: parse(v.shown) ?? Math.round(v.total)} : null;
      m.range = archive.track(item, line, now, reading);
      m.lastRange = !live && rec && m.range ? 'Last trade · ' + leg(rec) + ' · sold ' + txt(rec.at) : '';
      // Keep the chart change anchored to its settled baseline. Its high/low caption
      // and the prominent range refer to the same observed scores from the first reading.
      if (line && m.range) line.observed = m.range;
      const priceLive = !!t && live && state(t.state) === 'live' && num(tAge) && tAge <= LIM.tag && num(t.now);
      const fresh = m.mirror && !m.hollow && !m.waiting && num(m.plus) && m.freshTone === 'live' &&
        num(vAge) && vAge <= LIM.tag && state(v?.state) === 'live' && enough(v) && (!live || (mine && priceLive && at >= secs(t?.fill)));
      const comp = compare(m,own,at,live && fresh);
      // The graph must never describe a change in coverage as a market move.
      if (live && line && (!comp || comp.coverage)) { line.back = null; line.backN = null; }
      m.brief = brief(m,t,comp,fresh,priceLive,mine && num(vAge) && vAge <= LIM.tag ? stop.rs : null);
      // A missing score frame is not a sale. Keep only a dated bid for
      // exactly this purchase while the independent view reconnects.
      let bid = live && t?.key ? root.ApexTrade?.currentSale?.(t.key) : null;
      bid ??= mine ? v.sale : null;
      if (!live || !t?.key || !num(t.fill) || lastBid?.key !== t.key ||
          lastBid?.qty !== t.units || lastBid?.paid !== t.paid || v && !mine) lastBid = null;
      if (bid?.full && bid.of===t?.units && t?.key && num(t.fill)) {
        lastBid = {key:t.key,qty:t.units,paid:t.paid,full:bid.full};
      } else if (!v && lastBid) {
        bid = {full:lastBid.full,of:t.units,net:null,state:'old',reason:'Waiting for depth',
          ageMs:Math.max(0,(wall()-lastBid.full.at)*1000)};
      }
      m.cash = live ? saleDisplay(t || {},bid,m.money,priceLive) : null;
      if (live && t) {
        const quoteLive = state(t.state) === 'live' && num(tAge) && tAge <= 5;
        m.board = board(t, mine ? v.cost : null, m.cash, quoteLive, peaks(own, t, extent(t, m.range), secs(t.at) ?? wall(), now));
        m.hit = { ...reach(t, quoteLive), entry: raceLine(t.entryRace) };
      } else m.board = m.hit = null;
      const drivers = mine && fresh && v.stockDrivers;
      if (drivers && num(drivers.at) && drivers.at >= secs(t?.fill) && drivers.validUntil >= wall() &&
          Array.isArray(drivers.support) && Array.isArray(drivers.oppose)) {
        const list = (items,sign) => items.filter(x=>txt(x?.symbol) && num(x.points) && x.points*sign>0).slice(0,2).map(x=>
          txt(x.symbol) + ' ' + (sign > 0 ? '+' : '−') + (Math.abs(x.points)<.01 ? '<0.01' : Math.abs(x.points).toFixed(2))).join(' · ');
        m.drivers = {positive:list(drivers.support,1), negative:list(drivers.oppose,-1),
          coverage: drivers.matched + (drivers.scope === 'top12' ? ' of top 12' : ' stocks matched') + ' · stock points out of 20'};
      }
      priceBase=live && t?.key && t.today && priceLive && mine && m.board && !m.selling ?
        {m,t,now,bid,own,cost:v.cost,comp,fresh,age:vAge??Infinity,
          until:Math.min(v.stockEvent?.validUntil??Infinity,v.stockDrivers?.validUntil??Infinity,
            num(t.chance?.at)?t.chance.at+5:Infinity, num(v.at)?v.at+5:Infinity)} : null;
      return { m, line: own ? line : null, now };
    }
    return { step, prices, save() { trail?.save(); mem.save(); archive.save(); peakSave(); } };
  }

  let paintQuote,paintMark;
  function quote(key, px, bid, ask, at) { paintQuote?.(key, px, bid, ask, at); }
  function mark(t,sale,at) { return paintMark?.(t,sale,at); }
  function start() {
    const host = root.document.getElementById('liveCard'); if (!host || host._live) return;
    host._live = true;
    const ctl = control(), ui = mount(host, {}, root.document.getElementById('liveTiles'), root.document.getElementById('liveSmall')); let queued = false;
    const view = q => { try { return q?.view?.() || null; } catch { return null; } };
    const doc = root.document;
    let ready = null, drawn = null, direct = null;
    const sameBoard = (q, key) => q.trade?.key === key && q.trade.status === 'held' && q.trade.state === 'live' && q.m.board;
    const paint = () => {
      queued = false;
      if (!ready || doc.hidden) return;
      const q = ready; ready = null; drawn = null;
      // An age or insight refresh may start either before OR after the
      // packet, while ApexTrade still has the previous frame's snapshot.
      // The price and cash must agree. Retire this override as soon as
      // the model changes, including a pause or sale on the same contract.
      if (direct) {
        if (sameBoard(q, direct.key) && root.ApexTrade?.quotePending?.(direct.key, direct.at)) {
          q.m.board[1] = direct.tile; q.m.printAt = direct.title;
          if(direct.mark){
            q.m.cash=direct.mark.cash;
            q.m.board[q.m.board.length-1]=direct.mark.tile;
          }
        } else direct = null;
      }
      ui.draw(q.m, q.line, q.now);
      if (q.trade?.status === 'held' && q.trade.state === 'live' && q.m.board) drawn = q.trade;
    };
    // Only address the purchase actually drawn. The model may already
    // describe another trade while the new card is waiting for its frame.
    paintQuote = (key, px, bid, ask, at) => {
      if (doc.hidden || !key || drawn?.key !== key) return;
      if (ready && !sameBoard(ready, key)) return;
      direct = ui.drawQuote(ready?.trade || drawn, px, bid, ask, at);
    };
    paintMark = (t,sale,at) => {
      if(doc.hidden || !t.key || drawn?.key!==t.key || ready&&!sameBoard(ready,t.key))return;
      const value=ui.drawMark(t,sale);
      // A depth-only revision may have no newer last trade. Keep the same
      // purchase's queued frame in sync even without a pending price tile.
      if (value && ready) {
        ready.m.cash = value.cash;
        ready.m.board[ready.m.board.length-1] = value.tile;
      }
      if (value && direct?.key===t.key && (at===null || direct.at===at)) direct.mark=value;
      return value?.cash || null;
    };
    // Taken in at every publication, also in a hidden tab, so the line has no hole. Drawn once a frame, only when seen.
    const take = (immediate = false, priceFrame = false, current = null, insight = null) => {
      const trade = current || view(root.ApexTrade);
      if (priceFrame && !doc.hidden && !ready && drawn?.key && drawn.key===trade?.key) {
        const fast=ctl.prices(trade);
        if (fast) { ui.drawMarket(fast); drawn=trade; return; }
      }
      ready = ctl.step(insight || view(root.ApexInsights), trade, priceFrame);
      ready.trade = trade;
      if (immediate) paint();
      else if (!queued && !doc.hidden) { queued = true; root.requestAnimationFrame(paint); }
    };
    // onTick has already collected the newest print and the intra-frame
    // extremes. Finish in that frame instead of queuing another redraw.
    doc.addEventListener('apex:view', e => {
      // While a new state is being installed, the previous account cannot
      // tell us if the incoming mark supersedes this quote. The account
      // refresh and its own insight update follow in the same call stack.
      if (direct && root.ApexTrade?.publicationPending?.()) return;
      take(true,false,null,e?.detail);
    });
    doc.addEventListener('apex:trade', e => {
      if (e.detail) direct = null;
      take(e.priceFrame === true, e.priceFrame === true, e.priceFrame === true ? e.detail : null);
    });
    doc.addEventListener('visibilitychange', () => { queued = false; direct = null; if (doc.hidden) ctl.save(); else take(); });
    root.addEventListener('pagehide', ctl.save);
    root.setInterval(take, 1000);      // ages count on when nothing arrives
    take();
  }
  root.ApexLiveCard = Object.freeze({ LIM, NINE, model, tradeRange, parts, rail, spread, board, reach, control, mount, start, quote, mark });
  if (root.document) { if (root.document.readyState === 'loading') root.document.addEventListener('DOMContentLoaded', start); else start(); }
})(typeof window !== 'undefined' ? window : globalThis);
