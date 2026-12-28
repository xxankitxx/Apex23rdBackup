'use strict';
// 25 Dec 2026 (docs/188): the closed folds at the foot of the page. Display only.
// 1. One live figure in the title of a closed fold (copied from what is already on the page; nothing is computed here).
// 2. A link, the Panels list or a #address opens the folds around its target first.
// 3. Straddle watch opens by itself once on an expiry day.
(() => {
  const $ = (id) => document.getElementById(id);
  const read = (sel) => (document.querySelector(sel)?.textContent || '').replace(/\s+/g, ' ').trim();
  const say = (id, text) => { const n = $('fig-' + id); if (n && n.textContent !== text) n.textContent = text; };
  const known = (x) => x && !/^[—–-]?$/.test(x);

  const FIG = {
    prices: () => [['Futures', '#fut'], ['Call', '#atmce'], ['Put', '#atmpe']]
      .map(([k, s]) => [k, read(s)]).filter((x) => known(x[1])).map((x) => x.join(' ')).join(' · ') || 'no prices yet',
    chart: () => known(read('#fut')) ? 'Futures ' + [read('#fut'), read('#futchg')].filter(known).join(' ') : 'no price yet',
    forecast: () => { const c = document.querySelector('#labglance .lab-chip b'); return (c?.textContent || '').trim() || 'waiting'; },
    evidence: () => {
      const r = window.ApexInsights?.view?.()?.rows?.find((x) => x.id === 'evidence');
      return r && Number.isFinite(r.value) ? `six rows ${r.value > 0 ? '+' : r.value < 0 ? '−' : ''}${Math.abs(Math.round(r.value))}` : 'no reading yet';
    },
    straddle: () => read('#swhint') || 'no reading yet',
    ideas: () => read('#idhint') || 'no reading yet',
    system: () => {
      const h = $('dhealth');
      return h?.classList.contains('bad') ? 'needs a look' : h?.classList.contains('warn') ? 'slow' : read('#feed') || 'waiting';
    },
  };
  let opened = '';
  function figures() {
    if (document.hidden) return;
    for (const k in FIG) { let t = ''; try { t = FIG[k](); } catch (e) { console.warn('fold title', k, e); } say(k, t); }
    // `S` is the last publication (app.js). An expiry day is the day the nearest weekly contract ends.
    const s = typeof S !== 'undefined' ? S : null, day = s?.now?.slice(0, 10);
    if (day && s.w0 === day && opened !== day) { opened = day; const f = $('fold-straddle'); if (f) f.open = true; }
  }

  function reveal(id) {
    let n = id && $(id), any = false;
    if (n?.tagName === 'DETAILS' && n.classList.contains('fold') && !n.open) n.open = any = true;
    for (let d = n?.parentElement?.closest('details'); d; d = d.parentElement?.closest('details')) if (!d.open) d.open = any = true;
    return any;
  }
  // Capture phase: the folds are open before the page's own link and list handlers measure where to go.
  document.addEventListener('click', (e) => {
    const a = e.target.closest?.('a[href^="#"], #posCall');
    if (a) reveal(a.id === 'posCall' || a.id === 'jumpScores' ? 'marketEvidence' : a.getAttribute('href').slice(1));
  }, true);
  document.addEventListener('change', (e) => { if (e.target.id === 'liveJump') reveal(e.target.value); }, true);
  const address = () => { const id = decodeURIComponent(location.hash.slice(1)); if (reveal(id)) $(id).scrollIntoView(); };
  window.addEventListener('hashchange', address);
  address();

  document.addEventListener('apex:view', figures);
  setInterval(figures, 1000);
  figures();
  window.ApexFolds = { reveal, figures };
})();
