'use strict';
// 25 Dec 2026 (docs/188): the closed folds at the foot of the page. Display only.
// 1. One live figure in the title of a closed fold (copied from what is already on the page; nothing is computed here).
// 2. A link, the Panels list or a #address opens the folds around its target first.
// 3. Straddle watch opens by itself once on an expiry day.
// 4. The strip under the header: the red warning, the laptop's note and the BOUGHT / SOLD line are each one line, side by side, with nothing cut.
(() => {
  const $ = (id) => document.getElementById(id);
  const read = (sel) => (document.querySelector(sel)?.textContent || '').replace(/\s+/g, ' ').trim();
  const say = (id, text) => { const n = $('fig-' + id); if (n && n.textContent !== text) n.textContent = text; };
  const known = (x) => x && !/^[—–-]?$/.test(x);

  const FIG = {
    prices: () => [['Futures', '#fut'], ['Call', '#atmce'], ['Put', '#atmpe']]
      .map(([k, s]) => [k, read(s)]).filter((x) => known(x[1])).map((x) => x.join(' ')).join(' · ') || 'no prices yet',
    chart: () => known(read('#fut')) ? 'Futures ' + [read('#fut'), read('#futchg')].filter(known).join(' ') : 'no price yet',
    forecast: () => {
      const chips = [...document.querySelectorAll('#labglance .lab-chip')].map((c) => [c.querySelector('small')?.textContent || '', c.querySelector('b')?.textContent || '']);
      const age = chips.find((c) => c[0] === 'Forecaster'), five = chips.find((c) => /^Next 5 min/.test(c[0]));
      if (!age) return 'waiting';
      const said = age[1].replace(/\b[A-Z]{2,}\b/g, (w) => w.toLowerCase());      // "STOPPED 10:21 on 25 Dec" keeps its month
      return !/^(live|waiting)/.test(said) ? (/forecast/i.test(said) ? '' : 'forecaster ') + said : five && /^±/.test(five[1]) ? 'next 5 min ' + five[1].split(' · ')[0] : said;
    },
    evidence: () => {
      // the same whole number as its tile, so one reading never shows two figures
      const r = window.ApexInsights?.view?.()?.rows?.find((x) => x.id === 'evidence');
      return r && Number.isFinite(r.points) ? `${r.points > 0 ? '+' : r.points < 0 ? '−' : ''}${Math.abs(r.points)} in the total` : 'no reading yet';
    },
    straddle: () => {
      const t = read('#swhint'), a = /straddle ([\d.,]+)/.exec(t), v = /VWAP ([\d.,]+)/.exec(t);
      return a ? `${a[1]}${v ? ` · average ${v[1]}` : ''}` : t || 'no reading yet';
    },
    ideas: () => read('#idhint').split(' · ')[0] || (/board off/i.test(read('#ideas')) ? 'off' : 'no reading yet'),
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

  // A line that is too long for the strip gives up whole parts, never half a word: first its time and lots, then its last sentences,
  // and at worst everything but its heading. The whole text is its tooltip.
  const flash = $('tradeflash'), warning = $('stale'), laptop = $('laptopalert'), strip = $('strip');
  let whole = '';
  function fit() {
    const head = flash.querySelector('b'), main = flash.querySelector('span'), small = flash.querySelector('small');
    // The laptop's note gives way in two steps when the warning, or the heading of a trade, would not fit beside it: first it keeps
    // only what is wrong ("LAPTOP ON BATTERY · 43% left."), and only when that is still too long it waits.
    if (laptop) {
      const tight = () => strip.scrollWidth > strip.clientWidth || !flash.hidden && !!head && flash.clientWidth < head.offsetWidth + 26;
      laptop.classList.remove('later', 'short');
      if (!laptop.hidden && tight()) {
        laptop.title = laptop.textContent;
        laptop.dataset.short = laptop.textContent.split(/(?<=\.) /).filter((x) => /^(LAPTOP|SCORE)/.test(x)).join(' ');
        laptop.classList.add('short');
        laptop.classList.toggle('later', !(warning.hidden && flash.hidden) && tight());
      }
    }
    if (flash.hidden || !main || !small) return;
    const over = () => flash.scrollWidth > flash.clientWidth;
    main.textContent = whole; small.hidden = main.hidden = false;
    small.hidden = over();
    for (let t = whole; over() && t;) { t = t.slice(0, Math.max(0, t.lastIndexOf('. '), t.lastIndexOf('; '), t.lastIndexOf(' · '))); main.textContent = t; }
    main.hidden = !main.textContent;                       // no gap is kept for words that are not there
  }
  if (flash && warning && typeof MutationObserver !== 'undefined') {
    new MutationObserver((list) => {
      if (list.some((x) => x.type === 'childList')) { whole = flash.querySelector('span')?.textContent || ''; flash.title = [...flash.children].map((n) => n.textContent).filter(Boolean).join(' · '); }
      fit();
    }).observe(flash, { childList: true, attributes: true, attributeFilter: ['hidden'] });
    for (const n of [warning, laptop]) if (n) new MutationObserver(fit).observe(n, { childList: true, attributes: true, attributeFilter: ['hidden'] });
    window.addEventListener('resize', fit);
  }

  document.addEventListener('apex:view', figures);
  setInterval(figures, 1000);
  figures();
  window.ApexFolds = { reveal, figures };
})();
