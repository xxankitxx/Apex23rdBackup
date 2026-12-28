// Chance that a price is reached, counted and not modelled. Same function as chance_reached.py; the 20 cases in cases.json hold both.
// chanceReached(distance, minuteMove, minutes, usualMove) -> how often in 100 the price got at least that far, or null.
//   distance    points from the price now to the target or level, up or down alike
//   minuteMove  average change from one minute to the next over the last 30 minutes, in points (averageMinuteMove below)
//   minutes     time allowed, 1.5 to 20
//   usualMove   what a minute usually moves: 4.8 points for an option bought about 50 points in the money, 7.2 for NIFTY
// Counted on 28 days, 19 October to 30 November 2026, judged once on 1 to 24 December. Table: counts.csv. Limits: research/ui30/doc195/17.md.
// It says how often a price is touched. It does not say which way the price goes, and not that a trade wins.
(function (root, make) {
  if (typeof module === 'object' && module.exports) module.exports = make();
  else root.ApexChance = make();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const STEPS = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.2, 1.4, 1.6, 1.8, 2, 2.25, 2.5, 3, 3.5, 4, 5];
  const REACHED = [43330, 38150, 35035, 31900, 28844, 25974, 23276, 20677, 18329, 16152, 14124, 10703, 7930, 5857, 4305, 3152, 2157, 1497, 718, 358, 197, 70];      // of LOOKS, at least that many times the usual distance away
  const LOOKS = 43330;
  const USUAL = Object.freeze({ option: 4.8, nifty: 7.2 });
  const number = x => typeof x === 'number' && Number.isFinite(x);

  // prices: one price a minute, oldest first. The last 31 are used; fewer than 6 is too short a record.
  function averageMinuteMove(prices) {
    const p = Array.isArray(prices) ? prices.slice(-31) : [];
    if (p.length < 6 || !p.every(number)) return null;
    let sum = 0;
    for (let i = 1; i < p.length; i++) sum += Math.abs(p[i] - p[i - 1]);
    return sum / (p.length - 1);
  }

  function chanceReached(distance, minuteMove, minutes, usualMove = USUAL.option) {
    if (![distance, minuteMove, minutes, usualMove].every(number)) return null;
    if (minuteMove < 0 || usualMove <= 0 || minutes < 1.5 || minutes > 20) return null;
    const r = Math.abs(distance) / ((minuteMove + usualMove) / 2 * Math.sqrt(minutes));
    if (r >= STEPS[STEPS.length - 1]) return 100 * REACHED[REACHED.length - 1] / LOOKS;
    let i = 1;
    while (STEPS[i] <= r) i++;
    const share = (r - STEPS[i - 1]) / (STEPS[i] - STEPS[i - 1]);
    return 100 * (REACHED[i - 1] + share * (REACHED[i] - REACHED[i - 1])) / LOOKS;
  }

  return Object.freeze({ chanceReached, averageMinuteMove, USUAL });
});
