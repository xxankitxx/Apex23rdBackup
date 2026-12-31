// 30 Dec (owner: "thoroughly develop the side watch panel"): what stands under the two Side watch badges. The two option charts as they
// were judged, what has to happen for the verdict to change, how many strikes agree, and each change of the day.
// Everything comes from the engine's side_watch file; nothing is judged here. DISPLAY ONLY.
(function (root) {
  'use strict';
  const num = x => typeof x === 'number' && Number.isFinite(x), n1 = x => num(x) ? x.toFixed(1) : '–';
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const at = n => { const m = 555 + 15 * n; return String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); };
  const SAY = { away: 'against', clear: 'with', unsettled: 'unclear' };

  // One sentence to act on.
  function headline(v) {
    const c = v.calls, p = v.puts;
    if (c === 'away' && p === 'away') return ['Both charts are against both sides', 'mixed'];
    if (c === 'away') return ['Stay away from CALLS' + (p === 'clear' ? ' · charts favour PUTS' : ''), 'down'];
    if (p === 'away') return ['Stay away from PUTS' + (c === 'clear' ? ' · charts favour CALLS' : ''), 'up'];
    return ['No side to avoid: the charts are not settled', 'mixed'];
  }

  // Candles against the line. Colour is the place of the whole candle: above, below, or touching the line.
  function chart(o, d, W = 360, H = 132) {
    const bars = [...(d?.bars || []), ...(d?.now ? [d.now] : [])].filter(b => Array.isArray(b) && b.length === 6 && b.every(num));
    if (!bars.length) return '<p class="sv-none">The first candle of today is still forming.</p>';
    const lo0 = Math.min(...bars.map(b => Math.min(b[3], b[5]))), hi0 = Math.max(...bars.map(b => Math.max(b[2], b[5]))), pad = Math.max(.5, .06 * (hi0 - lo0)), lo = lo0 - pad, hi = hi0 + pad;
    const top = 6, bot = H - 20, y = p => +(bot - (p - lo) / (hi - lo) * (bot - top)).toFixed(1), w = W / 25, x = n => +((n + .5) * w).toFixed(1);
    const g = bars.map(b => {
      const [n, op, h, l, c, ln] = b, k = l > ln ? 'over' : h < ln ? 'under' : 'touch', forming = b === d?.now, a = y(Math.max(op, c)), z = y(Math.min(op, c));
      return `<g class="sv-${k}${forming ? ' forming' : ''}"><title>${at(n)} to ${at(n + 1)}${forming ? ', still forming' : ''}: high ${n1(h)}, low ${n1(l)}, line ${n1(ln)}</title><path d="M${x(n)} ${y(h)}V${y(l)}"/><rect x="${(x(n) - w * .32).toFixed(1)}" y="${a}" width="${(w * .64).toFixed(1)}" height="${Math.max(1.5, z - a).toFixed(1)}"/></g>`;
    }).join('');
    const line = bars.length > 1 ? bars.map((b, i) => (i ? 'L' : 'M') + x(b[0]) + ' ' + y(b[5])).join('') : `M${(x(bars[0][0]) - w / 2).toFixed(1)} ${y(bars[0][5])}h${w.toFixed(1)}`;
    const ticks = [3, 11, 19].map(n => `<text x="${(n * w).toFixed(1)}" y="${H - 5}">${at(n)}</text>`).join('');
    return `<svg class="sv-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(o.strike)} ${o.side === 'CE' ? 'CALL' : 'PUT'}, 15-minute candles against its line">${g}<path class="sv-line" d="${line}"/>${ticks}</svg>`;
  }
  function card(o, d) {
    const put = o.side === 'PE', name = `${esc(o.strike)} ${put ? 'PUT' : 'CALL'}`, k = o.state === 1 ? 'over' : o.state === 0 ? 'under' : 'touch';
    if (!num(o.px)) return `<div class="sv-card"><header><b>${name}</b><span>no reading</span></header></div>`;
    const sellers = o.state === 1 ? 'its sellers are losing' : o.state === 0 ? 'its sellers are winning' : 'no whole candle on one side yet';
    return `<div class="sv-card" data-k="${k}"><header><b>${name}</b><strong>₹${n1(o.px)}</strong><span>line ₹${n1(o.line)} · ${o.gap_pct >= 0 ? '+' : '−'}${Math.abs(o.gap_pct).toFixed(1)} %</span></header>` +
      chart(o, d) + `<p><i class="sv-dot"></i>${o.state === -1 ? 'Undecided' : 'Last whole candle ' + (o.state ? 'above' : 'below') + ' its line' + (o.since ? ' since ' + esc(o.since) : '')}: ${sellers}</p></div>`;
  }
  // What is still missing before a side turns clear: a whole 15-minute candle, on which chart, on which side of which price.
  function missing(v, side) {
    const own = side === 'CE' ? v.call : v.put, opp = side === 'CE' ? v.put : v.call, out = [], nm = o => `${o.strike} ${o.side === 'CE' ? 'CALL' : 'PUT'}`;
    if (opp.state !== 0) out.push(`one whole candle under ₹${n1(opp.line)} on the ${nm(opp)} (now ₹${n1(opp.px)})`);
    if (own.state !== 1) out.push(`one whole candle over ₹${n1(own.line)} on the ${nm(own)} (now ₹${n1(own.px)})`);
    return out;
  }
  function needs(v) {
    const row = (name, side) => { const m = missing(v, side); return `<li><b>${name}</b><span>${m.length ? 'needs ' + esc(m.join(' and ')) : 'clear now'}</span></li>`; };
    return `<div class="sv-needs"><h4>What would turn each side clear${v.story?.next ? ` <small>next candle closes ${esc(v.story.next)}</small>` : ''}</h4><ul>${row('CALLS', 'CE')}${row('PUTS', 'PE')}</ul></div>`;
  }
  function breadth(v) {
    const row = (name, d) => { if (!d?.of) return ''; const a = 100 * d.above / d.of, b = 100 * d.below / d.of;
      return `<li><b>${name}</b><u aria-hidden="true"><i class="over" style="width:${a.toFixed(1)}%"></i><i class="under" style="width:${b.toFixed(1)}%"></i></u><span>${d.above} above · ${d.below} below${d.of - d.above - d.below ? ' · ' + (d.of - d.above - d.below) + ' undecided' : ''}</span></li>`; };
    return `<div class="sv-breadth"><h4>All watched strikes against their own lines</h4><ul>${row('Puts', v.story?.put)}${row('Calls', v.story?.call)}</ul></div>`;
  }
  function turns(v) {
    const T = (v.story?.turns || []).slice(-8);
    return T.length ? `<div class="sv-turns"><h4>How the verdict moved today</h4><ol>${T.map(q => `<li><time>${esc(q[0])}</time> calls ${SAY[q[1]] || '–'} · puts ${SAY[q[2]] || '–'}</li>`).join('')}</ol></div>` : '';
  }
  function html(v) {
    const [t, k] = headline(v);
    return { head: `<p class="sv-head" data-k="${k}">${t}</p>`,
      body: v.story ? `<div class="sv-charts">${card(v.put, v.story.put)}${card(v.call, v.story.call)}</div><p class="sv-key"><i class="over"></i>candle above its line <i class="under"></i>below <i class="touch"></i>touching: changes nothing <i class="line"></i>average price since 09:15 on ${esc(v.asof || 'the session before')}</p>${needs(v)}<div class="sv-two">${breadth(v)}${turns(v)}</div>` : '' };
  }
  root.ApexSideView = Object.freeze({ html, headline, chart, missing });
})(typeof window !== 'undefined' ? window : globalThis);
