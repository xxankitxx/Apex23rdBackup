"""The trade's own figures: faults K1-9, K1-10, K3-3, K3-6 (page half of K3-5), K3-9, K3-10, K3-12, K3-13, K3-20. py -3.13 mend_b.py ROOT"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sub import sub
R = sys.argv[1].rstrip('/')
sub(R + '/apex/static/app.js', [
 # K3-13: a result of a few paise is ₹0, without a sign
 ('const inr = (x) => nil(x) ? "—" : (x < 0 ? "−" : "") + "₹"', 'const inr = (x) => nil(x) ? "—" : (x < 0 && Math.round(-x) ? "−" : "") + "₹"', 1),
 ('const sinr = (x) => nil(x) ? "—" : (x > 0 ? "+" : "") + inr(x);', 'const sinr = (x) => nil(x) ? "—" : (x > 0 && Math.round(x) ? "+" : "") + inr(x);', 1),
 ('      accountINR.format(row.gross) : "—";', '      accountINR.format(Math.round(row.gross) ? row.gross : 0) : "—";', 1),
 # K3-10: the top line and the card show one figure
 ('  const b = (S && S.book) || {}, open = pa ? own : rs;', '  const cv = window.ApexTrade?.view?.(), b = (S && S.book) || {}, open = cv?.status === "held" && Number.isFinite(cv.netRs) ? cv.netRs : pa ? own : rs;', 1),
 # K3-6: a pause in which the guard lets stops act on these prices is no pause for the held price (the engine sends it: engine_main.py, same day)
 ('const old = frozen || p.mark_stale || bo.on, px =', 'const old = frozen || p.mark_stale || bo.on && !bo.exits_ok, px =', 1),
 # K1-10, K3-6: on a price that stands still the best stands still too
 ('      mem.best = Math.max(mem.best ?? -1e9, p.best_prem || 0,', '      if (!old || mem.best == null) mem.best = Math.max(mem.best ?? -1e9, p.best_prem || 0,', 1),
 # K3-12: the sign comes when the voice says it (voice.py: within 4 % of the entry price); a Nifty level keeps its own measure
 ('      const nearS = nearHold(mem.stop, lv.stopFrac, nowMs), nearT = nearHold(mem.target, lv.targetFrac, nowMs);',
  '      const span4 = .16 * p.entry, f4 = lv.all.map((x) => x.est || x.left === null || !(span4 > 0) ? x.frac : x.left / span4).filter(Number.isFinite);\n'
  '      const nearS = nearHold(mem.stop, f4.length ? Math.min(...f4) : lv.stopFrac, nowMs), nearT = nearHold(mem.target, lv.target > 0 && Number.isFinite(px) && span4 > 0 ? (lv.target - px) / span4 : lv.targetFrac, nowMs);', 1),
 # K1-10: a best that never paid the charge of buying is no best
 ('bestRs: debit === null || !(mem.best > 0) ? null : mem.best * qty - debit,', 'bestRs: debit === null || !(mem.best > 0) || mem.best * qty <= debit ? null : mem.best * qty - debit,', 1),
 # K3-9: per cent over the price paid, as the engine counts it
 ('      v.netPct = v.netRs === null || !(debit > 0) ? null : 100 * v.netRs / debit;', '      v.netPct = v.netRs === null || !(paid * qty > 0) ? null : 100 * v.netRs / (paid * qty);', 1),
 # K3-3, K1-9: the per cent stays after the sale
 ('side: t.rr, rs: l.rs, words: l.words,', 'side: t.rr, rs: l.rs, pct: Number.isFinite(l.rs) && (ac ? t.fill_entry : t.entry) * t.qty > 0 ? 100 * l.rs / ((ac ? t.fill_entry : t.entry) * t.qty) : null, words: l.words,', 1),
 ('units: t.qty ?? null, netRs: v.receipt.rs, bestRs:', 'units: t.qty ?? null, netRs: v.receipt.rs, netPct: v.receipt.pct, bestRs:', 1),
])
sub(R + '/apex/static/live-card.js', [
 ('netRs: t.netRs ?? r.rs, lots:', 'netRs: t.netRs ?? r.rs, netPct: t.netPct ?? r.pct, lots:', 1),      # K3-20
])
