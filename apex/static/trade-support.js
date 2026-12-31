// 30 Dec (owner: "tell me a few things in the live panel in a distinct manner when a trade is taken"): two answers inside the live
// card. 1) does the Side watch support the trade held; 2) is Nifty nearer the pin risk level (Vajra's) on the trade's side.
// Green supports, red does not, grey has no fresh reading. DISPLAY ONLY: no score, book or account reads any of it.
(function (root) {
  'use strict';
  const num = x => typeof x === 'number' && Number.isFinite(x), inr = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 });
  const word = s => /^(CE|CALL)$/i.test(s || '') ? 'CALL' : /^(PE|PUT)$/i.test(s || '') ? 'PUT' : '';
  const istDay = s => new Date((s + 19800) * 1000).toISOString().slice(0, 10);
  // `state` is the last whole 15-minute candle that stood on one side, not the price now, and before 09:30 it is the last session's
  // (`since` then carries the date). The words must say so: the price beside them can be on the other side.
  const SIDE_OLD = 200, PIN_OLD = 12;
  const none = (title, why) => ({ tone: 'none', mark: '○', title, why });

  // v: the engine's side_watch file. t: {side, expiry} of the trade held, or null. now: seconds.
  function side(v, t, now) {
    if (!v || v.ok !== true) return none('Side watch: no reading', v && v.why || 'Waiting for its file');
    if (v.day !== istDay(now)) return none('Side watch: no reading today', 'Last reading ' + v.day);
    if (!num(v.made) || now - v.made > SIDE_OLD) return none('Side watch: reading is old', 'Last read at ' + (v.t || '?'));
    const say = k => k === 'clear' ? 'with' : k === 'away' ? 'against' : 'unclear';
    if (!t) return none('Side watch now', 'Calls ' + say(v.calls) + ' · puts ' + say(v.puts));
    const w = word(t.side), k = w === 'CALL' ? v.calls : w === 'PUT' ? v.puts : null;
    if (!k) return none('Side watch: no reading', 'The side of the trade is not known');
    if (t.expiry && v.expiry && t.expiry !== v.expiry) return none('Side watch: no reading', 'It reads another expiry');
    const leg = o => o && num(o.px) && num(o.line) ? o.state === 1 || o.state === 0 ?
      `${o.strike} ${word(o.side)}: last whole candle ${o.state === 1 ? 'above' : 'below'} its line${o.since ? ' (since ' + o.since + ')' : ''}` : `${o.strike} ${word(o.side)}: no whole candle on one side yet` : '';
    const why = [leg(v.put), leg(v.call)].filter(Boolean).join(' · ');
    return k === 'clear' ? { tone: 'for', mark: '✓', title: `Side watch supports this ${w}`, why } :
      k === 'away' ? { tone: 'against', mark: '✗', title: `Side watch does not support this ${w}`, why } :
        { tone: 'mixed', mark: '–', title: `Side watch is undecided on this ${w}`, why };
  }

  // p: /api/pin. The owner's rule: nearer the lower level supports a PUT, nearer the upper level supports a CALL, anything else does not.
  function pin(p, t, now) {
    if (!p || p.ok !== true) return none('PIN risk: no reading', p && p.why || 'Waiting for Vajra');
    if (!num(p.at) || now - p.at > PIN_OLD) return none('PIN risk: reading is old', "Vajra's levels have stopped updating");
    const away = (d, name, at) => `${Math.abs(Math.round(d))} ${d < 0 ? 'beyond' : 'from'} ${name} ${inr.format(at)}`;
    const why = `Nifty ${inr.format(p.spot)} · ${away(p.to_lower, 'lower', p.lower)} · ${away(p.to_upper, 'upper', p.upper)}` + (p.held ? ' · levels being held' : '');
    const at = Math.max(0, Math.min(100, 100 * (p.spot - p.lower) / (p.upper - p.lower)));
    if (!t || !word(t.side)) return { ...none('PIN risk now', why), at };
    const ok = p.near === (word(t.side) === 'CALL' ? 'upper' : 'lower');
    return ok ? { tone: 'for', mark: '✓', title: 'PIN risk supports this trade', why, at } : { tone: 'against', mark: '✗', title: 'PIN risk is not supportive of this trade', why, at };
  }
  // The owner's words when both agree: "PIN risk also supports this trade".
  function both(v, p, t, now) {
    const a = side(v, t, now), b = pin(p, t, now);
    if (a.tone === 'for' && b.tone === 'for') b.title = 'PIN risk also supports this trade';
    return [a, b];
  }

  const HTML = ['side', 'pin'].map(k => `<div class="ls ls-${k}" data-tone="none"><i class="ls-m" aria-hidden="true"></i><div><b></b><span></span>` +
    (k === 'pin' ? '<div class="ls-bar" aria-hidden="true"><small>LOWER · PUT</small><u><s></s></u><small>UPPER · CALL</small></div>' : '') + '</div></div>').join('');

  function start() {
    const doc = root.document, host = doc.getElementById('liveSupport');
    if (!host) return;
    host.innerHTML = HTML;
    const box = [...host.children].map(e => ({ e, m: e.querySelector('.ls-m'), t: e.querySelector('b'), w: e.querySelector('span'), s: e.querySelector('s') }));
    let last = null, busy = false, sig = '';
    const live = () => { try { return typeof S === 'undefined' || !S || S.mode !== 'replay'; } catch { return true; } };   // app.js's state
    function trade() {
      let t = null; try { t = root.ApexTrade?.view?.(); } catch { t = null; }
      return t && t.status === 'held' && word(t.side) ? { side: t.side, expiry: /^\d{4}-\d\d-\d\d/.exec(t.expiry || '')?.[0] || null } : null;
    }
    function draw() {
      const t = trade(), now = Date.now() / 1000, r = both(root.apexSideWatch, live() ? last : { ok: false, why: 'Not read in a replay' }, t, now);
      const s = JSON.stringify([r, !!t]); if (s === sig) return; sig = s;
      host.dataset.held = t ? 'yes' : 'no';
      r.forEach((q, i) => {
        const b = box[i]; b.e.dataset.tone = q.tone; b.m.textContent = q.mark; b.t.textContent = q.title; b.w.textContent = q.why;
        if (b.s) { b.e.dataset.bar = num(q.at) ? 'yes' : 'no'; b.s.style.left = (num(q.at) ? q.at : 50).toFixed(1) + '%'; }
      });
    }
    async function poll() {
      if (busy || doc.hidden || !live()) return;
      busy = true;
      const stop = new AbortController(), timer = root.setTimeout(() => stop.abort(), 3000);
      try { const r = await root.fetch('/api/pin', { cache: 'no-store', signal: stop.signal }); if (r.ok) last = await r.json(); else last = { ok: false, why: 'Restart the dashboard to read Vajra' }; }
      catch { /* the last reading stands until it is too old */ }
      finally { root.clearTimeout(timer); busy = false; }
      draw();
    }
    doc.addEventListener('apex:trade', e => { if (!e.priceFrame) draw(); });
    root.setInterval(() => { draw(); poll(); }, 1000);
    draw(); poll();
  }
  root.ApexSupport = Object.freeze({ side, pin, both });
  if (root.document) { if (root.document.readyState === 'loading') root.document.addEventListener('DOMContentLoaded', () => root.setTimeout(start, 0)); else root.setTimeout(start, 0); }
})(typeof window !== 'undefined' ? window : globalThis);
