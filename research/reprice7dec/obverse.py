"""7 Dec, owner: when a premium grew at the same index level, was the opposite option (same strike) falling faster,
and did those events do better? 'other' = the opposite option's price minus its fair price at that level (points):
below zero = it lost more than time decay alone takes. Groups fixed before looking. In-sample, 33 tapes."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from study import episodes
OUT = os.path.join(os.path.dirname(__file__), "out")
F = pd.read_parquet(os.path.join(OUT, "findings.parquet"))
v = F[F.src == "visit"].copy()
days = sorted(F.day.unique()); half = days[len(days) // 2]
def line(d):
    if not len(d): return "n=   0"
    a, b = d[d.day < half], d[d.day >= half]
    h = lambda x: f"{100 * (x.w10 == 1).mean():4.0f}% of {len(x):3d}" if len(x) else "   - of   0"
    return (f"n={len(d):4d}  lost {100 * (d.w10 == 0).mean():5.1f}%  won {100 * (d.w10 == 1).mean():5.1f}%  30-min {d.ret30.mean():+6.1f}%  | halves won {h(a)} / {h(b)}")
L = []
for side in ("CE", "PE"):
    vs = v[v.side == side]; ep0 = episodes(vs, vs.held)
    L.append(f"\n================ {'calls' if side == 'CE' else 'puts'}: {len(ep0)} events; opposite option known for {ep0.other.notna().sum()} ================")
    L.append(f"opposite option: fell beyond decay in {100 * (ep0.other < 0).mean():.0f}% of events, median {ep0.other.median():+.2f} pts; fell by more than this one grew in {100 * (-ep0.other > ep0.extra).mean():.0f}%")
    for nm, ep in (("all days", ep0), ("non-expiry days", ep0[~ep0.dte0]), ("expiry days", ep0[ep0.dte0])):
        L.append(f"--- {nm}")
        L.append("  all                                   " + line(ep))
        G = (("opposite fell faster than this grew   ", -ep.other > ep.extra),
             ("opposite fell, but by less            ", (ep.other < 0) & (-ep.other <= ep.extra)),
             ("opposite also dearer than fair        ", ep.other >= 0),
             ("panel word: lean (fell 1/2 bar+)      ", ep.kind == "lean"), ("panel word: alone (about fair)        ", ep.kind == "alone"),
             ("panel word: both (dearer too)         ", ep.kind == "both"))
        for lab, m in G:
            L.append("  " + lab + line(ep[m]))
        if nm == "all days":
            q = ep.other.quantile([1 / 3, 2 / 3]).values
            for lab, m in ((f"third, fell most (below {q[0]:+.1f})        ", ep.other <= q[0]), ("third, middle                         ", (ep.other > q[0]) & (ep.other <= q[1])),
                           (f"third, fell least (above {q[1]:+.1f})       ", ep.other > q[1])):
                L.append("  " + lab + line(ep[m]))
            L.append(f"  rank correlation, opposite's extra with the 30-minute result: {ep.other.corr(ep.ret30, method='spearman'):+.3f}")
txt = "\n".join(L); open(os.path.join(OUT, "obverse.txt"), "w", encoding="utf-8").write(txt); print(txt)
