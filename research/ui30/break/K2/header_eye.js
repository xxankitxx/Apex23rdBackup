// K2: which parts of the header can really be seen (hit test at their middle), ten looks a second; written as the word "hdr"
(() => { if (window.__hdr || !window.__k2) return 'no'; window.__hdr = 1; const V = window.__vt, now = () => +(V ? V.now : Date.now() / 1000).toFixed(2); let was = '';
  const seen = (e) => { if (!e || e.hidden) return false; const r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return false; const h = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!h && (e === h || e.contains(h)); };
  const cut = (e) => e && (e.scrollWidth > e.clientWidth + 1);
  const look = () => { const a = []; for (const l of document.querySelectorAll('.jumps .links a')) if (seen(l)) a.push(l.textContent.trim()); if (seen(document.querySelector('#liveJump'))) a.push('Panels'); if (seen(document.querySelector('#hdrange'))) a.push('H/L'); if (seen(document.querySelector('#vixchg'))) a.push('VIXchange');
    for (const [n, s] of [['money', '#daypnl'], ['nifty', '#spot'], ['change', '#spotsub'], ['vix', '#vix'], ['clock', '#clock'], ['phase', '#phase'], ['feed', '#feed']]) if (!seen(document.querySelector(s))) a.push('NO ' + n);
    const v = a.join(','); if (v !== was) { was = v; window.__k2.L.fr.push([now(), 'hdr', v]); } };
  setInterval(look, 100); look(); return 'on'; })()
