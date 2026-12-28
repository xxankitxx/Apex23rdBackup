/* Mock-up only. Every figure is made up. The sum is the page's own: callTotal in apex/static/insight-model.js:482,
   the plain average of the readings that answered, times 100. Here each reading's share of that total is its points. */
(() => {
  const el = id => document.getElementById(id);
  const MINUS = '−', sg = n => n > 0 ? '+' + n : n < 0 ? MINUS + -n : '0';
  const inr = n => (n < 0 ? MINUS : '+') + '₹' + Math.abs(Math.round(n)).toLocaleString('en-IN');
  const put = (node, text) => { if (node.textContent !== text) node.textContent = text; };
  const clock = s => new Date(s * 1000).toISOString().slice(11, 19);
  const mmss = s => s < 60 ? `${s} s` : `${Math.floor(s / 60)} min ${String(s % 60).padStart(2, '0')} s`;

  // name on the tile, held only?, the steps it moves in (0 = smoothly), as the real readings do
  const READ = [['Market evidence', 0, 0], ['Premium forecast', 0, 0], ['Market conditions', 1, .2], ['Which side now', 0, .25], ['Other books', 1, 0],
    ['Chart side', 0, 1], ['Premium held up', 0, .5], ['Past trades like this', 1, 0], ['Price forecaster', 0, .5]];
  const FOR = [.35, .62, .6, .75, .5, 1, 0, .33, -.5], SPLIT = [.07, -.24, .2, .75, -.33, 0, 0, .33, -.5], AGN = [-.32, -.6, -.6, -.75, .33, -1, -.5, 0, .5];
  const BUY = [.22, .41, .2, .5, .33, 0, 0, .33, -.5];
  const PB = 'Pullback book', OR = 'Opening-range book';
  const T0 = 37800;                      // 10:30:00
  // x: where the readings end · held: seconds since the purchase when the state opens · pct: profit
  const S = {
    flat: { b: 'No trade', own: 'no', x: [.12, .3, null, .5, null, 0, 0, null, .5], leg: '25450 PUT ▼', team: 'No trade open', lbl: `WAITING FOR ${PB.toUpperCase()} OR ${OR.toUpperCase()}` },
    signal: { b: 'Signal, waiting for a fill', own: 'wait', x: [.22, .41, null, .5, null, 0, 0, null, .5], leg: '25450 PUT ▼', team: OR, lbl: 'BOOK ASKING TO BUY' },
    bought: { b: 'Just bought', own: 'yes', x: BUY, held: 1, pct: -.9, team: OR },
    for: { b: 'Held for', own: 'yes', x: FOR, held: 372, pct: 8.4, team: OR },
    split: { b: 'Held split', own: 'yes', x: SPLIT, held: 611, pct: 2.1, team: OR },
    against: { b: 'Held against', own: 'yes', x: AGN, held: 845, pct: -6.3, team: OR },
    missing: { b: 'One reading missing', own: 'yes', x: FOR, held: 431, pct: 7.2, team: OR, gone: 1 },
    old: { b: 'Data 8 s old', own: 'yes', x: FOR, held: 468, pct: 7.7, team: OR, age: 8 },
    lost: { b: 'Feed lost 30 s', own: 'yes', x: FOR, held: 490, pct: 7.7, team: OR, age: 30 },
    few: { b: 'Too few readings', own: 'yes', x: FOR, held: 520, pct: 7.1, team: OR, few: 1 },
    sold: { b: 'Sold (result)', own: 'done', x: FOR, held: 733, pct: 11.8, team: OR, final: 1 },
    closed: { b: 'Market closed', own: 'done', x: AGN, held: 1024, pct: -9.6, team: PB, final: 2, leg: '25350 CALL ▲' }
  };
  const names = Object.keys(S), COST = 112320;
  let cur = 'flat', t = 0, last = [], auto = null, lastState = null;

  // --- made-up motion, the same every time -------------------------------------------------
  const wob = (i, s) => .05 * Math.sin(s / 6 + i * 2) + .035 * Math.sin(s / 2.3 + i);
  function readings(st, s) {                       // s = seconds since the purchase (or since the state opened, when flat)
    const span = st.held || 60, k = st.held ? Math.min(1, s / span) : 1;
    return READ.map(([, heldOnly, step], i) => {
      if (st.x[i] == null) return null;
      const from = st.held > 5 ? BUY[i] : st.x[i];
      let v = from + (st.x[i] - from) * k + (st.x[i] === 0 && step ? 0 : wob(i, s));
      if (step) v = Math.round(v / step) * step; else if (heldOnly) v = Math.round(v * 6) / 6;
      return Math.max(-1, Math.min(1, v));
    });
  }
  // The real sum, then whole points that add up to it exactly (what is left after rounding down goes to the largest remainders).
  function score(x) {
    const n = x.filter(v => v != null).length; if (!n) return { total: null, pts: x, n, FOR: 0, AGN: 0 };
    const raw = x.map(v => v == null ? null : 100 * v / n), total = Math.round(raw.reduce((a, v) => a + (v || 0), 0));
    const pts = raw.map(v => v == null ? null : Math.floor(v + 1e-9));
    let left = total - pts.reduce((a, v) => a + (v || 0), 0);
    raw.map((v, i) => [v == null ? -1 : v - pts[i], i]).sort((a, b) => b[0] - a[0]).forEach(([, i]) => { if (left > 0) { pts[i]++; left--; } });
    return { total, pts, n, FOR: pts.reduce((a, v) => a + Math.max(0, v || 0), 0), AGN: -pts.reduce((a, v) => a + Math.min(0, v || 0), 0) };
  }
  const tone = n => n >= 20 ? 'for' : n <= -20 ? 'agn' : 'split';      // the page's own limits, CALL.take and CALL.away

  // --- the board ---------------------------------------------------------------------------
  el('tiles').innerHTML = READ.map(([n]) => `<div class="tl"><h2>${n}</h2><b></b><u><i></i></u><span></span></div>`).join('');
  const tiles = [...el('tiles').children];

  function draw() {
    const st = S[cur], held = st.held != null, age = st.age ? st.age + t : 0;
    const s = held ? (st.final ? st.held : st.held + (st.age ? 0 : t)) : t + 60;     // old data and a finished trade stand still
    const full = readings(st, s), x = full.slice();
    if (st.gone != null) x[st.gone] = null;
    if (st.few) for (let i = 2; i < 9; i++) x[i] = null;
    const now = score(st.few ? full : x);                     // too few: the last whole score stays, marked old
    const entry = held ? score(BUY).total : score(readings(st, 0)).total;
    const card = el('card'), own = held && !st.final;
    card.dataset.own = st.own; card.dataset.few = st.few ? 'yes' : 'no';
    card.dataset.age = st.final ? 'final' : age >= 20 ? 'lost' : age > 5 ? 'old' : 'live';

    put(el('team'), st.team); put(el('teamLbl'), st.lbl || (st.final ? 'BOOK THAT TOOK THIS TRADE' : 'BOOK TAKING THIS TRADE'));
    put(el('ownIcon'), { no: '○', wait: '◔', yes: '●', done: '■' }[st.own]);
    put(el('ownWord'), st.final === 2 ? 'MARKET CLOSED' : st.final ? `SOLD · ${st.pct > 0 ? 'WON' : 'LOST'}` : st.own === 'wait' ? 'WAITING TO BUY' : held ? 'BOUGHT · HOLDING' : 'NOT BOUGHT');
    put(el('ageWord'), st.final ? 'Final' : age > 5 ? `${age >= 20 ? 'No data' : 'Data old'} · ${age} s` : 'Live');
    put(el('say'), {
      flat: 'This is only the best candidate right now. Nothing is bought.',
      signal: `The book gave its signal ${t + 2} s ago. The order is waiting for a seller. Nothing is bought yet.`,
      bought: `Bought ${mmss(s)} ago. The score starts here.`,
      for: `Held for ${mmss(s)}. Most readings are with this trade.`, split: `Held for ${mmss(s)}. The readings disagree with each other.`,
      against: `Held for ${mmss(s)}. Most readings are against it. The book’s own exit rules decide the sale.`,
      missing: `Held for ${mmss(s)}. One reading has stopped answering. The other 8 make the score.`,
      old: `Nothing new for ${age} s. Hollow figures are the last ones received.`,
      lost: `The data feed has stopped. Hollow figures are from ${clock(T0 + (st.held || 0))}, ${age} s ago.`,
      few: `Held for ${mmss(s)}. Only 2 readings answer, and a score needs 3. The hollow score is ${t + 6} s old.`,
      sold: `Sold after ${mmss(s)}. The score below is the one at the sale.`,
      closed: 'The last trade of the day and its score at the sale. The market opens at 09:15.'
    }[cur]);

    const tn = tone(now.total);
    el('totalBox').dataset.tone = tn;
    const when = st.final ? 'AT SALE' : st.few ? `${t + 6} s AGO` : age > 5 ? `${age} s AGO` : 'NOW';
    const sum = `SCORE ${when} <b class="f">${now.FOR}</b> ${MINUS} <b class="a">${now.AGN}</b> =`; if (el('totalLbl').innerHTML !== sum) el('totalLbl').innerHTML = sum;
    put(el('total'), sg(now.total));
    put(el('forPts'), String(now.FOR)); put(el('agnPts'), String(now.AGN));
    const count = f => { const n = now.pts.filter(f).length; return `${n} reading${n === 1 ? '' : 's'}`; };
    put(el('forN'), count(v => v > 0)); put(el('agnN'), count(v => v < 0));
    const was = age > 5 || st.final || st.few ? 'WAS ' : '';
    put(el('verdict'), was + { for: held ? 'WITH THE TRADE' : 'FOR THIS OPTION', split: 'NO CLEAR LEAD', agn: held ? 'AGAINST THE TRADE' : 'AGAINST THIS OPTION' }[tn]);
    const still = st.final || age > 5 || st.few, d = still ? 0 : now.total - score(readings(st, Math.max(held ? 0 : -9, s - 10)).map((v, i) => i === st.gone ? null : v)).total;
    put(el('moveIcon'), st.final ? '■' : still ? '❚❚' : d >= 2 ? '▲' : d <= -2 ? '▼' : '→'); put(el('moveWord'), st.final ? 'final' : still ? 'stopped' : d >= 2 ? 'rising' : d <= -2 ? 'falling' : 'steady');
    const p = (now.total + 100) / 2; el('needle').style.left = p + '%';
    el('fill').style.left = Math.min(50, p) + '%'; el('fill').style.width = Math.abs(p - 50) + '%';

    // money
    const pct = held ? st.pct + (own && !st.age ? .35 * Math.sin(s / 5) : 0) : 0, rs = COST * Math.round(pct * 10) / 1000;
    el('money').dataset.cash = !held ? '' : rs > 0 ? 'up' : rs < 0 ? 'down' : '';
    put(el('leg'), st.leg || '25450 PUT ▼'); put(el('lots'), held ? '12 lots' : 'not bought');
    put(el('cashLbl'), st.final ? 'RESULT AFTER CHARGES' : held ? (rs < 0 ? 'LOSS ' : 'PROFIT ') + (age > 5 ? when : 'IF SOLD NOW') : 'PROFIT');
    put(el('cash'), held ? inr(rs) : '₹0'); put(el('pct'), held ? `${rs < 0 ? '▼ ' + MINUS : '▲ +'}${Math.abs(pct).toFixed(1)} %` : '0.0 %');
    put(el('paid'), held ? 'paid ₹144.00' : 'asking ₹144.00');

    // tiles
    tiles.forEach((tile, i) => {
      const [b, bar, word] = [tile.children[1], tile.children[2].firstChild, tile.children[3]];
      const silent = x[i] == null && full[i] != null, later = full[i] == null, v = silent ? score(full).pts[i] : now.pts[i];
      const kind = later ? 'later' : silent ? 'out' : v > 0 ? 'for' : v < 0 ? 'agn' : 'even';
      if (last[i] && last[i] !== kind && lastState === cur) { tile.classList.remove('flip'); void tile.offsetWidth; tile.classList.add('flip'); }
      last[i] = tile.dataset.v = kind;
      const sign = later ? '–' : v > 0 ? `<i>▲</i>+${v}` : v < 0 ? `<i>▼</i>${MINUS}${-v}` : '<i>●</i>0';
      if (b.innerHTML !== sign) b.innerHTML = sign;
      put(word, later ? 'After the buy' : silent ? `Not counted · ${t + (st.few ? 6 : 12)} s` : v > 0 ? 'For' : v < 0 ? 'Against' : 'Even');
      const w = later ? 0 : Math.abs(full[i]) * 50; bar.style.width = w + '%'; bar.style.left = (full[i] < 0 ? 50 - w : 50) + '%';
    });
    const n = st.few ? 2 : now.n, of = held ? 9 : 6;
    put(el('each'), `${n} of ${of} readings count. ` + (st.few ? 'At least 3 are needed.' : `Each gives or takes up to ${Math.round(100 / n)} points. ${now.FOR} for ${MINUS} ${now.AGN} against = ${sg(now.total)}.`));

    // the line
    put(el('lineLbl'), held ? 'SCORE SINCE BOUGHT' : 'LAST MINUTE');
    const ch = now.total - entry; put(el('since'), `${sg(entry)} → ${sg(now.total)}  ${ch > 0 ? '▲ up ' + ch : ch < 0 ? '▼ down ' + -ch : 'no change'}`);
    line(st, s, held, age, entry, now.total);
    lastState = cur;
    api.sum = [now.FOR, now.AGN, now.total, now.pts];
  }

  function line(st, s, held, age, entry, total) {
    const svg = el('line'), W = svg.clientWidth, H = svg.clientHeight, L = 34, R = W - 12, B = H - 20;
    const len = Math.max(60, s + age), top = Math.abs(total) > 58 ? 100 : 60, y = v => 4 + (top - v) / (2 * top) * (B - 4), x = k => L + (R - L) * k / len;
    const step = Math.max(1, Math.ceil(s / 90)); let pts = '';
    for (let k = 0; k <= s; k += step) pts += `${x(k).toFixed(1)},${y(k === 0 && held ? entry : score(readings(st, k)).total).toFixed(1)} `;
    pts += `${x(s).toFixed(1)},${y(total).toFixed(1)}`;
    const hr = v => `<line x1="${L}" x2="${R}" y1="${y(v)}" y2="${y(v)}" stroke="${v ? '#2a4a60' : '#82a0b0'}" stroke-dasharray="${v ? '3 4' : ''}"/><text x="${L - 6}" y="${y(v) + 4.5}" text-anchor="end">${sg(v)}</text>`;
    svg.innerHTML = `<rect x="${L}" y="${y(top)}" width="${R - L}" height="${y(20) - y(top)}" fill="rgba(61,220,151,.07)"/><rect x="${L}" y="${y(-20)}" width="${R - L}" height="${y(-top) - y(-20)}" fill="rgba(255,107,94,.07)"/>` +
      hr(20) + hr(0) + hr(-20) + `<polyline points="${pts}" fill="none" stroke="#e2edf3" stroke-width="2.5" stroke-linejoin="round"/>` +
      (age ? `<line x1="${x(s)}" x2="${x(s + age)}" y1="${y(total)}" y2="${y(total)}" stroke="#ffc24b" stroke-width="3" stroke-dasharray="3 4"/>` : '') +
      `<circle cx="${x(0)}" cy="${y(held ? entry : score(readings(st, 0)).total)}" r="5" fill="#0f2130" stroke="#e2edf3" stroke-width="2"/><circle cx="${x(s)}" cy="${y(total)}" r="5" fill="${age || st.few ? '#0f2130' : '#fff'}" stroke="#fff" stroke-width="2"/>` +
      `<text x="${L}" y="${H - 3}">${held ? 'bought' : '1 min ago'}</text><text x="${R}" y="${H - 3}" text-anchor="end">${st.final ? 'sold' : 'now'}</text>`;
  }

  // --- the strip -----------------------------------------------------------------------------
  function go(n) { cur = n; t = 0; draw(); [...el('strip').children].forEach(b => b.setAttribute('aria-pressed', String(b.dataset.n === n))); }
  const stop = () => { clearInterval(auto); auto = null; el('auto').setAttribute('aria-pressed', 'false'); };
  const by = d => names[(names.indexOf(cur) + d + names.length) % names.length];
  el('strip').innerHTML = names.map((n, i) => `<button type="button" data-n="${n}">${i + 1} ${S[n].b}</button>`).join('');
  el('strip').onclick = e => { const n = e.target.dataset?.n; if (n) { stop(); go(n); } };
  el('prev').onclick = () => { stop(); go(by(-1)); }; el('next').onclick = () => { stop(); go(by(1)); };
  el('auto').onclick = () => { if (auto) return stop(); el('auto').setAttribute('aria-pressed', 'true'); go(names[0]); auto = setInterval(() => go(by(1)), 5000); };
  setInterval(() => { t++; draw(); }, 1000);
  addEventListener('resize', draw);

  // --- checks used by drive.mjs ---------------------------------------------------------------
  const lum = c => { const v = c.match(/[\d.]+/g).slice(0, 3).map(n => { n /= 255; return n <= .03928 ? n / 12.92 : ((n + .055) / 1.055) ** 2.4; }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; };
  function back(e) { for (; e; e = e.parentElement) { const c = getComputedStyle(e).backgroundColor, a = c.match(/[\d.]+/g); if (a.length < 4 || +a[3] > .9) return c; } return 'rgb(4,12,19)'; }
  function audit() {
    const r = e => { const q = e.getBoundingClientRect(); return [q.x, q.y, q.width, q.height].map(Math.round).join(' '); }, cut = [], low = []; let minpx = 99;
    for (const e of el('card').querySelectorAll('small,h1,h2,b,span,em,strong,p')) {
      if (!e.textContent.trim() || e.closest('svg')) continue;
      const range = document.createRange(); range.selectNodeContents(e); const q = range.getBoundingClientRect(), box = (e.closest('.tl,.sb-own,.sb-age,.sb-money,.sb-side,.sb-total,.sb-line,.sb-team,.sb-say,.sb-foot')).getBoundingClientRect();
      if (q.right > box.right + 1 || q.left < box.left - 1 || q.bottom > box.bottom + 2) cut.push(e.textContent.slice(0, 40) + ` (${Math.round(q.right - box.right)} over, ${Math.round(q.bottom - box.bottom)} below)`);
      const c = getComputedStyle(e); minpx = Math.min(minpx, parseFloat(c.fontSize));
      const a = lum(c.color), b = lum(back(e)), k = (Math.max(a, b) + .05) / (Math.min(a, b) + .05); if (k < 4.5) low.push(e.textContent.slice(0, 25) + ' ' + k.toFixed(1));
    }
    const f = el('foot').children; if (f[0].getBoundingClientRect().right > f[1].getBoundingClientRect().left - 8) cut.push('footer lines touch');
    const box = {}; for (const id of ['top', 'team', 'own', 'age', 'say', 'forBox', 'totalBox', 'agnBox', 'money', 'lineBox', 'meter', 'cash', 'pct', 'verdict', 'foot'])
      box[id] = ['team', 'cash', 'pct', 'verdict'].includes(id) ? String(Math.round(el(id).getBoundingClientRect().y)) : r(el(id));
    tiles.forEach((e, i) => box['tile' + i] = r(e));
    const [a, b, c, pts] = api.sum;
    return { cut, low, minpx, box, card: r(el('card')), sum: api.sum, adds: a - b === c && pts.reduce((m, v) => m + (v || 0), 0) === c };
  }
  function soak(sec) { let bad = 0, n = 0, moved = 0, was; const ref = JSON.stringify(audit().box), k = cur; for (const q of names) { go(q); was = null; for (let i = 0; i < sec; i++) { t = i; draw(); const r = audit(); n++; if (!r.adds || r.cut.length || JSON.stringify(r.box) !== ref) bad++; if (q === 'for') { if (was != null && was !== r.sum[2]) moved++; was = r.sum[2]; } } } go(k); return `${n} seconds drawn, ${bad} with a sum, cut-off or movement fault; total changed in ${moved} of ${sec - 1} seconds (held for)`; }
  const api = window.SB = { S, names, go, audit, soak, state: () => cur, sum: [] };
  go(names.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'flat');
})();
