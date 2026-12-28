// The level picture on the page. DISPLAY ONLY: it takes this second's values from the two published views (ApexInsights, ApexTrade),
// remembers which two walls are shown, and lets level-scene.js draw them in two places. No score, no rule, no vote.
// Its name on the page is ApexLevelPicture: ApexLevels is the level engine behind the score and must never be touched.
// Loaded after level-scene.js and before live-card.js. Without a fresh price the last picture stays, with its age.
(function (root) {
  'use strict';
  const LS = root.LevelScene, doc = root.document;
  if (!LS || !doc) return;
  const num = Number.isFinite, clock = () => root.performance.now() / 1000, view = q => { try { return q?.view?.() || null; } catch { return null; } };
  const COUNTED = [33600, 53400];      // seconds of the day, 09:20 to 14:50: the hours for which the chances were counted (report 195/17)
  const saleFee = value => 1.18 * (20 + value * .0003563) + value * .0015;      // as in insight-research.js, one order; used only when no exact sale is at hand
  let kept = null, src = null, data = null; const minute = new Map();      // the last price of the future in each minute seen here

  function take() {
    const v = view(root.ApexInsights), t = view(root.ApexTrade), r = v?.levels;
    if (num(r?.price)) src = { r, got: clock(), age: num(r.ageMs) ? r.ageMs / 1000 : 0 };
    const now = src?.r.now, age = src ? src.age + clock() - src.got : null, m = num(now) ? Math.floor(now / 60) : null;
    if (m !== null && age < 3) { minute.set(m, src.r.price); for (const k of minute.keys()) if (k < m - 31 || k > m) minute.delete(k); }
    // How often a price that far away was reached within ten minutes. It needs the usual minute of the last 20 sessions, a figure
    // written once a night (report 195/17). Without it, or outside the counted hours, no chance is shown.
    const C = root.ApexChance, usual = root.ApexUsualMinute, move = C && num(usual) && now > COUNTED[0] && now < COUNTED[1] ? C.averageMinuteMove([...minute].filter(x => x[0] < m).map(x => x[1])) : null;
    let trade = null;
    if (t?.status === 'held') {
      const sale = v?.sale, exact = sale && num(sale.net) && sale.ageMs <= 3000 && sale.units === t.units;
      trade = { side: t.side, units: t.units, now: t.now, net: exact ? sale.net : num(t.netRs) && num(t.units * t.now) ? t.netRs - saleFee(t.units * t.now) : null,
        delta: t.delta, gamma: t.gamma, stop: t.stop, target: t.target, targetPoints: t.niftyToTarget };
    }
    const out = LS.prepare({ price: src?.r.price, age, now, usual, minutesLeft: num(t?.leavesInS) ? t.leavesInS / 60 : undefined, levels: src?.r.near, trade }, kept,
      num(move) ? p => C.chanceReached(p, move, 10, usual) : null);
    kept = out.kept; data = out.data;
    const full = doc.getElementById('levelScene'); if (full && full.getClientRects().length) LS.paint(full, data);
  }
  root.ApexLevelPicture = Object.freeze({ view: () => data, small: box => LS.paint(box, data, { small: true }) });
  doc.addEventListener('apex:view', take); root.setInterval(take, 1000); take();
})(window);
