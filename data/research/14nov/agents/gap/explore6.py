"""reversal gap: gap against the prior day's late action. three definitions, three sub-eras, underlying only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd, lab1s
m = lab1s.meta(); ks = sorted(m)
T = pd.read_parquet("gapstats.parquet").set_index("day")
rows = []
for d in T.index:
    j = ks.index(d); P = m[ks[j - 1]]; em = m[d]["em"]
    ph, pl, pc = P["h"].max(), P["l"].min(), P["c"][-1]
    rows.append(dict(day=d, loc=(pc - pl) / (ph - pl) if ph > pl else 0.5, pbody=(pc - P["o"][0]) / em, plast=(pc - P["c"][-61]) / em))
X = T.join(pd.DataFrame(rows).set_index("day"))
X["sub"] = np.where(X.era == "found", "found", np.where(X.index < "2023-11-14", "pre1", "pre2"))
s = np.sign(X.g); X["ag"] = X.g.abs()
X["locg"] = np.where(s > 0, X["loc"], 1 - X["loc"]); X["bodyg"] = s * X.pbody; X["lastg"] = s * X.plast
def t(v): return v.mean() / (v.std() / np.sqrt(len(v))) if len(v) > 2 else np.nan
defs = {"loc<=0.3": X.locg <= 0.3, "loc<=0.4": X.locg <= 0.4, "loc<=0.5": X.locg <= 0.5, "loc>0.5": X.locg > 0.5,
        "prior body against": X.bodyg < -0.2, "prior last-hour against": X.lastg < -0.1, "prior last-hour with": X.lastg > 0.1}
for z in (0.1, 0.2, 0.3, 0.5):
    for nm, msk in defs.items():
        x = X[(X.ag >= z) & msk]
        line = [f"z{z} {nm:24s}"]
        for sb in ("pre1", "pre2", "found"):
            y = x[x["sub"] == sb]
            line.append(f"{sb}: n={len(y):3d} 60={y.f5_60.mean():+.2f}({t(y.f5_60):+.1f}) 120={y.f5_120.mean():+.2f}({t(y.f5_120):+.1f}) up/dn={y.up5.mean():.2f}/{y.dn5.mean():.2f}")
        print("  ".join(line))
