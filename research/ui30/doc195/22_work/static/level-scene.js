// The level picture: the Nifty future between the next wall below it and the next wall above it. DISPLAY ONLY.
// Plain data in, picture out: no clock, no network, no hidden memory, and no vote in the score.
//
//   scene(data)                 the full picture, as HTML text (level-scene.css draws it)
//   scene(data, {small:true})   the same picture in two lines, for the second small card (62 px high)
//   prepare(input, kept, reach) values of one second -> {data, kept}. `kept` is the only memory; the caller holds it
//   paint(host, data, options)  puts the picture on the page and changes only what differs, so nothing flashes
//
// data = { price, age,                              last trade of the future, and how many seconds ago
//          below, above: null | {at, tests:[1,0,1], broken, touch},   tests: one entry a visit, 1 = held, 0 = broke, oldest first
//          trade: null | {side:'CE'|'PE', below, above, sooner, unsure},   rupees after charges if ALL of it were sold at that wall, or null
//                 unsure: rupees; a smaller result than this gets no colour
//                 sooner: {below, above}: null | {kind:'stop'|'target', points}: the rule sells before the wall; the rupees are those
//          chance: null | {below, above} }           how often in 100 the price gets there within ten minutes (counted table)
// Whether a wall will hold is written as "unknown", always. No number for it exists (docs/195 research, reports 14, 16, 18).
(function (root, make) {
  if (typeof module === 'object' && module.exports) module.exports = make();
  else root.LevelScene = make();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const REACH = 40;       // Nifty points drawn to either side. A wall farther away stands at the edge, behind a cut in the road
  const OLD = 5;          // seconds without a trade of the future: from here the price is old and says so
  const VISIT = 300;      // tests less than five minutes apart are one visit
  const MEMORY = 2700;    // a test counts for 45 minutes, as in insight-levels.js
  const STAY = 60;        // a nearer wall must last this long before it takes the place of the one shown
  const CROSSED = 60;     // a broken wall stays in the picture, crossed, for this long
  const USUAL = 6.5;      // points: a usual minute of Nifty, only if the caller has no fresh figure
  const SIDES = ['below', 'above'];
  const ok = Number.isFinite;
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
  const whole = x => Math.round(x).toLocaleString('en-IN');
  // On four recorded trades the money said was off by 1,700 rupees in the middle case (measure.mjs): so steps of 500,
  // and no colour for a result smaller than that error (1.5 % of the position): too close to call.
  const rupees = x => { const n = Math.round(x / 500) * 500; return (n < 0 ? '−' : n > 0 ? '+' : '') + '₹' + Math.abs(n).toLocaleString('en-IN'); };
  const tone = (x, unsure) => x <= -(unsure || 250) ? 'ls-minus' : x >= (unsure || 250) ? 'ls-plus' : 'ls-even', UNSURE = 0.015;
  const percent = c => c >= 100 ? '✓' : c < 5 ? '<5%' : c > 95 ? '>95%' : Math.round(c / 5) * 5 + '%';      // ✓ = the price is at the wall now. Steps of five: the table is no finer
  const stateOf = w => !w ? 'none' : w.broken ? 'broken' : w.tests?.length ? 'tested' : 'new';
  const held = w => w.tests.filter(Boolean).length;

  // ---------- drawing ----------
  const WALL = {      // solid = tested, hollow = not tested, crossed = broken
    tested: '<rect x="3" y="1" width="10" height="38" rx="2"/>',
    new: '<rect x="4" y="2" width="8" height="36" rx="2"/>',
    broken: '<rect x="4" y="2" width="8" height="36" rx="2"/><path d="M1 9 15 31M15 9 1 31"/>',
  };
  const pips = w => '<i class="ls-pips">' + w.tests.slice(-5).map(x => `<i class="ls-${x ? 'held' : 'broke'}"></i>`).join('') + '</i>';

  function road(d, live) {
    const wall = side => {
      const w = d[side];
      if (!w || !ok(d.price)) return '';
      // From the edge of the ball to the face of the wall: the true distance. A wall the price leans on, not yet broken, touches the ball.
      const points = Math.max(0, side === 'below' ? d.price - w.at : w.at - d.price), far = points > REACH, sign = side === 'below' ? '-' : '+';
      const end = d.trade?.sooner?.[side], at = share => `left:calc(50% ${sign} ${share.toFixed(2)}% ${sign} var(--ls-touch))`;
      const from = p => at(p > REACH ? 43 : p / REACH * 36);      // the last stretch of the road belongs to the cut and to the walls beyond it
      return (far ? `<i class="ls-cut" style="${at(38.7)}"></i>` : '') + (end && end.points <= REACH ? `<i class="ls-end ls-is-${end.kind}" style="${from(end.points)}"></i>` : '') +
        `<svg class="ls-wall ls-${stateOf(w)}" style="${from(points)}" viewBox="0 0 16 40" aria-hidden="true">${WALL[stateOf(w)]}</svg>`;
    };
    const way = side => !d.trade ? '' : (d.trade.side === 'PE') === (side === 'below') ? ' ls-good' : ' ls-bad';
    return `<i class="ls-line ls-below${way('below')}"></i><i class="ls-line ls-above${way('above')}"></i>${wall('below')}${wall('above')}` +
      `<i class="ls-ball${live ? '' : ' ls-old'}"></i>`;
  }

  function scene(d, { small = false } = {}) {
    d = d || {};
    const seen = ok(d.price), live = seen && !(d.age > OLD), t = d.trade || null, ahead = !t ? null : t.side === 'PE' ? 'below' : 'above';
    const priced = t && SIDES.some(s => d[s] && ok(t[s])), chance = live && d.chance || null, any = d.below || d.above;
    const put = (cls, side, inner) => `<div class="${cls} ls-${side}${d[side] ? '' : ' ls-none'}">${inner}</div>`, mid = inner => `<div class="ls-mid">${inner}</div>`;
    const both = (side, near, far) => side === 'below' ? far + near : near + far;      // `near` stands next to the road on either side
    const place = side => { const w = d[side]; return !w ? `<em>no level${any ? '' : ' yet'}</em>` :
      both(side, `<b>${whole(w.at)}</b>`, w.touch && !w.broken ? '' : `<i class="ls-way">${side === 'below' ? '▼' : '▲'}</i>`); };      // at the wall: neither above nor below
    const money = (side, sign) => { if (!d[side]) return ''; if (!ok(t[side])) return '<b class="ls-even">–</b>';
      const end = t.sooner?.[side]; return both(side, `<b class="${tone(t[side], t.unsure)}">${sign}${rupees(t[side])}</b>`, end ? `<em>${end.kind}</em>` : ''); };
    const now = !seen ? '' : `<b>${whole(d.price)}</b>`, late = !seen ? 'no price yet' : live ? '' : d.age < 90 ? Math.round(d.age) + ' s old' : Math.round(d.age / 60) + ' min old';
    const shell = (form, inner) => `<div class="ls ${form}" role="img" aria-label="${esc(say(d))}">${inner}</div>`;

    if (small) {
      const what = late || (!any ? '' : t ? (priced ? '≈ ₹ if sold' : 'value unknown') : chance ? 'reached? ten min' : '');
      const second = side => t ? (priced ? money(side, '') : '') : chance && d[side] && ok(chance[side]) ? `<b>${percent(chance[side])}</b>` : '';
      return shell('ls-small', `<div class="ls-top">future ${now}${what ? ' · ' + what : ''}</div>` +
        SIDES.map(s => put('ls-at', s, place(s)) + put('ls-rs', s, second(s))).join('') + `<div class="ls-road">${road(d, live)}</div>`);
    }

    const rows = [];
    rows.push(put('ls-at', 'below', place('below')) +
      `<div class="ls-road"><span class="ls-now">${now} ${late || 'future'}</span>${road(d, live)}</div>` + put('ls-at', 'above', place('above')));
    if (t && any) rows.push(put('ls-rs', 'below', money('below', '≈ ')) + mid(!priced ? 'value unknown' : SIDES.every(s => !d[s] || t.sooner?.[s]) ? '' : 'if sold') + put('ls-rs', 'above', money('above', '≈ ')));
    if (chance && any) {
      const bar = side => { if (!d[side] || !ok(chance[side])) return '';
        const b = `<i class="ls-bar"><i style="width:${Math.max(2, Math.min(100, chance[side])).toFixed(0)}%"></i></i>`, n = side === ahead || chance[side] >= 100 ? `<b>${percent(chance[side])}</b>` : '';
        return both(side, b, n); };
      rows.push(put('ls-chance', 'below', bar('below')) + mid('reached? ten min') + put('ls-chance', 'above', bar('above')));
    }
    if (any) {
      // Words and figures for the wall the trade needs (both walls while flat); the other wall shows the same as small squares.
      const tests = side => { const w = d[side], s = stateOf(w), said = !ahead || side === ahead || !d[ahead] || stateOf(d[ahead]) !== 'tested';
        if (s === 'none') return '';
        if (s !== 'tested') return s === 'new' ? 'untested' : 'broken';
        const words = said ? `<span>tested <b>${w.tests.length}</b>, held <b>${held(w)}</b></span>` : '';
        return both(side, pips(w), words); };
      rows.push(put('ls-tests', 'below', tests('below')) + mid('holds? <b class="ls-unknown">unknown</b>') + put('ls-tests', 'above', tests('above')));
    }
    return shell('ls-full', rows.join(''));
  }

  // The whole picture in one sentence, for a screen reader and as the note under the mouse.
  function say(d) {
    if (!d || !ok(d.price)) return 'Nifty future: no price yet.';
    const out = [`Nifty future ${whole(d.price)}${d.age > OLD ? ', ' + Math.round(d.age) + ' seconds old' : ''}.`];
    for (const s of SIDES) {
      const w = d[s], name = 'Wall ' + s;
      if (!w) { out.push(`${name}: no level yet.`); continue; }
      const k = stateOf(w), r = d.trade && d.trade[s], c = !(d.age > OLD) && d.chance ? d.chance[s] : null;
      out.push(`${name}: ${whole(w.at)}, ${w.touch && k !== 'broken' ? 'at the price now' : whole(Math.abs(w.at - d.price)) + ' points away'}, ` +
        (k === 'broken' ? 'just broken' : k === 'new' ? 'not tested' : `tested in ${w.tests.length} visits, held in ${held(w)}`) +
        (!d.trade ? '' : !ok(r) ? '; value there unknown' : d.trade.sooner?.[s] ? `; the ${d.trade.sooner[s].kind} sells before that, about ${rupees(r)} after charges` :
          `; the whole position sold there, after charges, about ${rupees(r)}`) +
        (ok(c) && c < 100 ? `; reached ${c < 5 ? 'fewer than 5' : c > 95 ? 'more than 95' : percent(c).slice(0, -1)} times in 100 within ten minutes` : '') + '.');
    }
    out.push('Whether a wall holds is not known.');
    return out.join(' ');
  }

  // ---------- from the values of one second to the picture's data ----------
  // One visit = tests less than five minutes apart. It held only if the price never went through during it.
  function visits(tests, now, side) {
    const out = [];
    for (const [t, s, kind] of [...tests].filter(x => x[1] === side && x[0] <= now && now - x[0] < MEMORY).sort((a, b) => a[0] - b[0])) {
      const last = out[out.length - 1];
      if (last && t - last.t < VISIT) { last.t = t; last.held = last.held && kind === 'held'; }
      else out.push({ t, held: kind === 'held' });
    }
    return out.map(v => v.held ? 1 : 0);
  }

  // Which two walls to show. The nearest one of the moment changes every few seconds and is often less than a minute's walk away.
  // So a wall counts from one usual minute away, stays until it is broken, and a nearer one takes its place only after a minute.
  function choose(kept, levels, price, now, usual) {
    const min = usual > 0 ? usual : USUAL, k = { broken: null, ...kept };
    for (const side of SIDES) {
      const dir = side === 'above' ? 1 : -1, was = k[side] || null;
      const next = levels.filter(z => (z.at - price) * dir >= min).sort((a, b) => (a.at - b.at) * dir)[0] || null;
      // The same wall: by its number, or by its place if the chart was started again in between.
      const same = was && (levels.find(z => z.id === was.id && Math.abs(z.at - was.at) < 1e-6) || levels.find(z => Math.abs(z.at - was.at) <= was.w)) || null;
      const through = was && (price - was.at) * dir >= 2 * was.w;
      let take = same, wait = null;
      if (through) { k.broken = { at: was.at, w: was.w, side, t: now }; take = next; }
      else if (!same) take = next;
      else if (next && (next.at - same.at) * dir < 0) {
        const since = ok(was.wait) ? was.wait : now;
        if (now - since >= STAY) take = next; else wait = since;
      }
      k[side] = take ? { id: take.id, at: take.at, w: take.w, wait } : null;
    }
    const b = k.broken;
    if (b && (now - b.t >= CROSSED || now < b.t || (price - b.at) * (b.side === 'above' ? 1 : -1) <= 0)) k.broken = null;   // a minute is over, or the price came back
    return k;
  }

  // What the option gains or loses by the time the future has moved that far: size and bend of its delta, nothing for time or volatility.
  function optionMove(delta, gamma, points) {
    let d = points; const edge = delta > 0 ? (points > 0 ? 1 : 0) : (points > 0 ? 0 : -1);
    if (gamma && (delta + gamma * points - edge) * points > 0) d = (edge - delta) / gamma;
    return delta * d + 0.5 * gamma * d * d + (delta + gamma * d) * (points - d);
  }
  const KEEP = 1 - 1.18 * 0.0003563 - 0.0015;       // of each rupee more or less, what is left after the charges of the sale
  // The whole position after the move to a wall, in rupees after both charges. Where the rule would sell on the way, at its stop
  // or its target, that sale is the answer: a loss the stop does not allow, or a gain beyond the target, is not on offer.
  function worth(t, points) {
    if (![t.net, t.units, t.delta, t.gamma].every(ok)) return { rs: null, end: null };
    const move = p => Math.max(ok(t.now) ? -t.now : -Infinity, optionMove(t.delta, t.gamma, p)), rs = m => t.net + t.units * KEEP * m;
    const until = m => { let a = 0, b = Math.abs(points); for (let i = 0; i < 20; i++) { const c = (a + b) / 2; if (Math.abs(move(Math.sign(points) * c)) < Math.abs(m)) a = c; else b = c; } return b; };      // points on the way to a price of the option
    const m = move(points), way = points * t.delta > 0;
    if (!way && ok(t.now) && ok(t.stop) && t.now + m <= t.stop) return { rs: rs(Math.min(0, t.stop - t.now)), end: { kind: 'stop', points: until(Math.min(0, t.stop - t.now)) } };
    if (way && ok(t.now) && ok(t.target) && t.now + m >= t.target) return { rs: rs(Math.max(0, t.target - t.now)), end: { kind: 'target', points: until(Math.max(0, t.target - t.now)) } };
    if (way && ok(t.targetPoints) && Math.abs(points) >= t.targetPoints) return { rs: rs(move(Math.sign(points) * Math.max(0, t.targetPoints))), end: { kind: 'target', points: Math.max(0, t.targetPoints) } };
    return { rs: rs(m), end: null };
  }

  // input: { price, age, now, usual, minutesLeft, levels:[{id, at, w, tests:[[time, side, 'held'|'break'|'timeout'|'gap'], ...]}],
  //          trade: null | {side, units, net, now, delta, gamma, stop, target, targetPoints} }    `now` and the tests' times are on the same clock, in seconds;
  // side of a test: 1 = the price stood above the wall, -1 = below it. net = rupees after both charges if all were sold now;
  // now, stop, target = prices of the option; targetPoints = Nifty points to a target that is a Nifty level.
  // reach(points) -> how often in 100 within ten minutes, or null. Without it, or when the trade must leave before that (minutesLeft), no chance is shown.
  function prepare(input, kept, reach) {
    const { price, age = 0, now, usual, trade = null } = input, levels = input.levels || [];
    if (!ok(price)) return { data: { price: null, age: null, below: null, above: null, trade: trade && { side: trade.side, below: null, above: null }, chance: null }, kept: kept || null };
    const k = choose(kept, levels, price, now, usual), data = { price, age, below: null, above: null, trade: null, chance: null };
    for (const side of SIDES) {
      const w = k[side], z = w && levels.find(x => x.id === w.id && Math.abs(x.at - w.at) < 1e-6);
      if (w) data[side] = { at: w.at, tests: visits(z?.tests || [], now, side === 'above' ? -1 : 1), broken: false, touch: (w.at - price) * (side === 'above' ? 1 : -1) <= w.w };
    }
    if (k.broken) data[k.broken.side === 'above' ? 'below' : 'above'] = { at: k.broken.at, tests: [], broken: true, touch: false };   // it now stands behind the price
    const at = fn => Object.fromEntries(SIDES.map(s => [s, data[s] ? fn(data[s].at - price) : null]));
    let to = p => p;                                        // where the rule sells first, the chance is the chance of that sale
    if (trade) { const v = at(p => worth(trade, p)); to = p => { const e = p < 0 ? v.below?.end : v.above?.end; return e ? e.points : p; }; data.trade = { side: trade.side, unsure: ok(trade.now) && ok(trade.units) ? UNSURE * trade.now * trade.units : null, below: v.below?.rs ?? null, above: v.above?.rs ?? null, sooner: { below: v.below?.end ?? null, above: v.above?.end ?? null } }; }
    if (reach && !(input.minutesLeft < 10)) { const c = at(p => reach(to(p))); if (SIDES.some(s => ok(c[s]))) data.chance = Object.fromEntries(SIDES.map(s => [s, data[s]?.touch ? 100 : c[s]])); }
    return { data, kept: k };
  }

  // ---------- on the page ----------
  // Same shape as before: only texts, classes and places change, so a wall glides and no element is thrown away.
  function morph(a, b) {
    if (a.nodeType !== b.nodeType || a.nodeName !== b.nodeName || a.childNodes.length !== b.childNodes.length) { a.replaceWith(b); return; }
    if (a.nodeType === 3) { if (a.data !== b.data) a.data = b.data; return; }
    for (const n of ['class', 'style', 'aria-label']) { const v = b.getAttribute(n); if (a.getAttribute(n) !== v) v === null ? a.removeAttribute(n) : a.setAttribute(n, v); }
    const next = [...b.childNodes]; [...a.childNodes].forEach((x, i) => morph(x, next[i]));
  }
  function paint(host, data, options) {
    const html = scene(data, options), first = !host.__ls;
    if (host.__ls === html) return;
    host.__ls = html;
    const box = host.ownerDocument.createElement('template'); box.innerHTML = html;
    if (first || !host.firstElementChild) host.replaceChildren(box.content); else morph(host.firstElementChild, box.content.firstElementChild);
    host.title = say(data);
  }

  return Object.freeze({ scene, say, prepare, choose, visits, worth, optionMove, paint, REACH, VISIT, STAY, CROSSED });
});
