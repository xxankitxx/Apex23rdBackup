"""s05: an independent population. c20_9y has 88 trades; the other books have 13,000+. If flow agreement told an option
buyer anything, it should show in THEIR trades too, whatever their entry style.

For every flow item and every family: the rank correlation between the item and the trade's return, ranked INSIDE each
(day, book) so that neither the day nor the book's style drives it. Trades of one day are heavily clustered (many books
fire on the same move), so the unit of evidence is the DAY: one correlation per day, then the mean over the 13 days,
its t-statistic (12 degrees of freedom) and on how many days the sign is the same.
"""
import time

import numpy as np
import pandas as pd

import flowlib as F

pd.set_option("display.width", 300)
pd.set_option("display.max_rows", 500)
pd.set_option("display.max_columns", 60)
t0 = time.time()
df = F.data()
ITEMS = F.NUM + F.DERIVED
df = df[~df.family.isin(["account", "raw", "control", "straddle", "apex"])].copy()
POPS = {"c20_live5": df.book.isin(F.LIVE), "c20_all": df.family.isin(["c20", "c20_twin"]), "non_c20": ~df.family.isin(["c20", "c20_twin"]),
        "spot": df.family == "spot", "t28": df.family == "t28", "lvl": df.family == "lvl", "gen2_n": df.family == "gen2_n",
        "gen2_p": df.family == "gen2_p", "gen2_s": df.family == "gen2_s", "fade_old": df.family == "fade_old",
        "v1_grid": df.family == "v1_grid", "edge": df.family == "edge"}
print({k: int(v.sum()) for k, v in POPS.items()})

out_t, out_m, out_pos = {}, {}, {}
for it in ITEMS:
    c = "w_" + it
    q = df.loc[df[c].notna(), ["day", "book", "family", c, "ret_pct"]].copy()
    gb = q.groupby(["day", "book"])
    n = gb[c].transform("size")
    q["xr"] = (gb[c].rank() - (n + 1) / 2) / n
    q["yr"] = (gb["ret_pct"].rank() - (n + 1) / 2) / n
    q = q[n >= 4]
    for pop, sel in POPS.items():
        g = q[sel.reindex(q.index).to_numpy()]
        rs = []
        for d, gd in g.groupby("day"):
            if len(gd) >= 10 and gd.xr.std() > 0 and gd.yr.std() > 0:
                rs.append(float(np.corrcoef(gd.xr, gd.yr)[0, 1]))
        rs = np.array(rs)
        if len(rs) >= 6:
            m, se = rs.mean(), rs.std(ddof=1) / np.sqrt(len(rs))
            out_m.setdefault(pop, {})[it] = round(m, 3)
            out_t.setdefault(pop, {})[it] = round(m / se, 2) if se > 0 else np.nan
            out_pos.setdefault(pop, {})[it] = f"{int((rs > 0).sum())}/{len(rs)}"
print(f"[{time.time() - t0:.0f}s]")
Tm, Tt, Tp = pd.DataFrame(out_m), pd.DataFrame(out_t), pd.DataFrame(out_pos)
print("\nmean over days of the within-(day, book) rank correlation of the item with the trade's return:")
print(Tm.to_string())
print("\nits t-statistic over the days (|t| > 2.18 is p < 0.05 two-sided with 12 d.f.; > 3.05 is p < 0.01):")
print(Tt.to_string())
print("\ndays with a positive correlation / days measured:")
print(Tp.to_string())
for pop in Tt.columns:
    t = Tt[pop].dropna()
    print(f"{pop:10s}: items {len(t)}, |t| > 2.18: {int((t.abs() > 2.18).sum())} (chance {0.05 * len(t):.1f}), |t| > 3.05: {int((t.abs() > 3.05).sum())} (chance {0.01 * len(t):.1f})"
          f"   strongest: " + ", ".join(f"{i} {v:+.1f}" for i, v in t.reindex(t.abs().sort_values(ascending=False).index).head(4).items()))
Tm.to_csv("s05_mean_rho.csv")
Tt.to_csv("s05_t.csv")
