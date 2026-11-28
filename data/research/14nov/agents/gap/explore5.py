"""gap vs the multi-day trend and the prior day's close location (1-min bars; pre1, pre2, found)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd, lab1s
m = lab1s.meta(); ks = sorted(m)
T = pd.read_parquet("gapstats.parquet").set_index("day")
cl = {d: m[d]["c"][-1] - m[d]["basis"] for d in ks}
rows = []
for d in T.index:
    j = ks.index(d)
    if j < 6: continue
    P = m[ks[j - 1]]; em = m[d]["em"]
    tr5 = (cl[ks[j - 1]] - cl[ks[j - 6]]) / em
    ph, pl, pc = P["h"].max(), P["l"].min(), P["c"][-1]
    loc = (pc - pl) / (ph - pl) if ph > pl else 0.5
    rows.append(dict(day=d, tr5=tr5, loc=loc))
X = T.join(pd.DataFrame(rows).set_index("day"), how="inner")
X["sub"] = np.where(X.era == "found", "found", np.where(X.index < "2023-11-14", "pre1", "pre2"))
X["ag"] = X.g.abs(); s = np.sign(X.g)
X["withtr"] = np.sign(X.tr5) == s
X["locg"] = np.where(s > 0, X["loc"], 1 - X["loc"])     # prior close near the extreme on the gap's side
def t(v): return v.mean() / (v.std() / np.sqrt(len(v))) if len(v) > 2 else np.nan
for z in (0.2, 0.4):
    for nm, msk in (("with5dtrend", X.withtr), ("against5dtrend", ~X.withtr), ("pc near gapside ext", X.locg > 0.7), ("pc near far ext", X.locg < 0.3)):
        x = X[(X.ag >= z) & msk]
        line = [f"z{z} {nm:22s}"]
        for sb in ("pre1", "pre2", "found"):
            y = x[x["sub"] == sb]
            line.append(f"{sb}: n={len(y):3d} f5_60={y.f5_60.mean():+.2f}({t(y.f5_60):+.1f}) f5_120={y.f5_120.mean():+.2f}({t(y.f5_120):+.1f}) eod={y.f5_eod.mean():+.2f}({t(y.f5_eod):+.1f})")
        print("  ".join(line))
