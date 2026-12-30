// The live account's record in three lines, from the nightly scorecard (data/conductor/scorecards).
// Read once on load and every five minutes from the gateway; the engine is never asked. Nothing is drawn
// until a scorecard exists, and a line is rewritten only when its words change.
(function (root) {
  'use strict';
  const inr = new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 });
  const num = x => typeof x === 'number' && Number.isFinite(x);
  const rs = x => !num(x) ? '–' : (Math.round(x) > 0 ? '+' : Math.round(x) < 0 ? '−' : '') + '₹' + inr.format(Math.abs(Math.round(x)));
  const tone = x => !num(x) || !Math.round(x) ? '' : x > 0 ? 'up' : 'down';
  const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const day = d => { const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(d || ''); return m ? +m[3] + ' ' + MON[+m[2] - 1] : ''; };
  const n = (k, one, many) => k + ' ' + (k === 1 ? one : many || one + 's');
  const CALL = { 'too early': 'Too early to tell', 'cannot tell yet': 'Cannot tell yet', 'a profit is showing': 'A profit is showing', 'a loss is showing': 'A loss is showing' };

  // the three lines, as plain data: [label, figure, tone of the figure, the few words after it]
  function lines(d) {
    if (!d || !d.day) return null;
    if (d.interim) return [['PARTIAL SESSION · ' + day(d.day), 'Closed early', '', 'Totals withheld until the closing review'],
      ...(d.previous ? [['LAST COMPLETE · '+day(d.previous.day),rs(d.previous.net_rs),tone(d.previous.net_rs),'After charges']] : [])];
    const a = d.last || {}, r = d.record || {}, e = d.enough || {};
    const out = [['LAST SESSION · ' + day(d.day), rs(a.net_rs), tone(a.net_rs), num(a.won) && num(a.lost) ? a.won + ' won · ' + a.lost + ' lost' : '']];
    out.push(['SINCE ' + day(r.since), rs(r.net_rs), tone(r.net_rs),
      num(r.days) ? n(r.days, 'day') + ' · ' + r.losing_days + ' losing · ' + r.won + ' won · ' + r.lost + ' lost' : 'No days yet']);
    const call = CALL[e.call] || (e.call ? String(e.call).slice(0, 40) : 'Too early to tell');
    out.push(['PROVEN?', call, e.call === 'a profit is showing' ? 'up' : e.call === 'a loss is showing' ? 'down' : '',
      num(e.trades) ? n(e.trades, 'trade') + (num(e.mean) ? ' · average ' + (e.mean > 0 ? '+' : e.mean < 0 ? '−' : '') + Math.abs(e.mean).toFixed(1) + ' % a trade' : '') : '']);
    const k = d.round;                                   // the improvement loop: the frozen live account against its challengers
    if (k && k.name) {
      const head = String(k.name).toUpperCase() + ' · ' + (k.over ? 'OVER' : 'SESSION ' + k.done + ' OF ' + k.sessions);
      if (k.review_pending) out.push([head, 'Review pending', '', 'ordinary ledger only · check the closing report']);
      else if (k.incomplete) out.push([head, 'Too few clean sessions', '', 'see Progress for which days']);
      else if (k.over && k.confirmed?.length) out.push([head, k.confirmed.join(', '), '', 'two matching rounds · review execution']);
      else if (k.over && k.flagged?.length) out.push([head, 'Objections to review', '', 'confirmation blocked for '+k.flagged.join(', ')+' · see Progress']);
      else if (k.over) out.push([head, k.passed && k.passed.length ? k.passed.join(', ') + ' is a candidate' : 'Live account stays', '', k.passed && k.passed.length ? 'must lead again next round' : 'no challenger passed']);
      else if (!k.done) out.push([head, n(k.challengers || 0, 'challenger'), '', 'first session is counted after its close']);
      else out.push([head, 'Counting', '', n(k.challengers || 0, 'challenger') + ' · read once, at the end']);
    }
    const v = d.overnight;                               // docs/248: one overnight rule on paper; no account trades it
    if (v && num(v.trades)) {
      const settled = /^(PASS|FAIL|DROP)/.exec(v.verdict || ''), o = v.open;
      out.push(['OVERNIGHT RULE · PAPER ONLY', v.trades ? rs(v.net_rs) : o ? 'First trade open' : 'No trade yet', v.trades ? tone(v.net_rs) : '',
        [v.trades ? v.lost + ' lost · ' + v.won + ' won' : '', v.trades && o ? 'one open' : '',
          settled ? { PASS: 'passed', FAIL: 'failed', DROP: 'dropped' }[settled[1]] : 'judged at ' + v.need + ' trades'].filter(Boolean).join(' · ')]);
    }
    return out;
  }

  function mount(box, fetcher, every) {
    if (!box) return null;
    let seen = '';
    function draw(d) {
      const L = lines(d), key = JSON.stringify(L);
      if (key === seen) return; seen = key;
      box.hidden = !L; if (!L) return;
      while (box.firstChild) box.removeChild(box.firstChild);
      for (const [label, fig, t, more] of L) {
        const s = document.createElement('span'), a = document.createElement('small'), b = document.createElement('b'), c = document.createElement('em');
        a.textContent = label; b.textContent = fig; if (t) b.className = t; c.textContent = more;
        s.append(a, b, c); box.appendChild(s);
      }
      box.title = 'The live account after charges, from the scorecard written after each session' + (d.basis ? ' (' + d.basis + ')' : '') + '. Shadow accounts are in the scorecard file.';
    }
    const load = () => fetcher().then(draw, () => {});
    load(); const timer = setInterval(load, every || 300000);
    return { draw, stop: () => clearInterval(timer) };
  }

  root.ApexRecordStrip = { lines, mount };
  if (root.document && root.fetch) {
    const start = () => mount(root.document.getElementById('recordStrip'),
      () => root.fetch('/api/record', { cache: 'no-store' }).then(r => r.ok ? r.json() : null));
    if (root.document.readyState === 'loading') root.document.addEventListener('DOMContentLoaded', start); else start();
  }
})(typeof window !== 'undefined' ? window : globalThis);
