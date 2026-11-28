"""A6: the HMM vol-state switch on the 1-minute proxy, PRE period (2022-11..2024-11-13, never used by the arena) and
found: stretch events, signed next-30-min continuation (em units) by P(busy). Day-clustered t."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import lab1s, rlab
def sp(d):
    if d < "2024-11-14": return "pre"
    if "2026-05-07" <= d <= "2026-10-16": return "found"
    return None
M = lab1s.meta(); rows = []
for d in sorted(M):
    s_ = sp(d)
    if s_ is None: continue
    m = M[d]; c = np.asarray(m["c"], float); em = m.get("em")
    if not em or not np.isfinite(em) or not np.isfinite(c).all(): continue
    hm = np.r_[np.nan, rlab.hmm_filter(np.diff(c), em)]
    for W, z in ((10, 0.2), (20, 0.3), (60, 0.5)):
        last = {1: -999, -1: -999}
        for t in range(max(W, 20), 345):
            mv = c[t] - c[t - W]
            if abs(mv) < z * em: continue
            sg = int(np.sign(mv))
            if t - last[sg] < W: continue
            last[sg] = t
            rows.append(dict(day=d, sp=s_, exp=bool(m["dte0"]), W=W, t=t, hmm=hm[t], y15=sg * (c[min(t + 15, 374)] - c[t]) / em,
                             y30=sg * (c[min(t + 30, 374)] - c[t]) / em, y60=sg * (c[min(t + 60, 374)] - c[t]) / em,
                             mfe=(np.max(sg * (c[t:min(t + 31, 375)] - c[t]))) / em, mae=(np.min(sg * (c[t:min(t + 31, 375)] - c[t]))) / em))
E = pd.DataFrame(rows)
def summ(g, col):
    d = g.groupby("day")[col].sum()
    t = d.mean() / (d.std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 and d.std() > 0 else np.nan
    return f"{g[col].mean():+.3f}({t:+.1f},{len(g)})"
for (spn, ex, W), g0 in E.groupby(["sp", "exp", "W"]):
    parts = []
    for nm, g in (("calm<.3", g0[g0.hmm < 0.3]), ("mid", g0[(g0.hmm >= 0.3) & (g0.hmm < 0.7)]), ("busy>=.7", g0[g0.hmm >= 0.7])):
        parts.append(f"{nm} y30 {summ(g, 'y30')} y15 {summ(g, 'y15')}")
    print(f"{spn:5s} {'EXP' if ex else 'nor'} S{W}: " + " | ".join(parts))
print(E.groupby(["sp", "exp"]).hmm.describe().round(2))
