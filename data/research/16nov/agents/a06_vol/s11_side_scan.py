"""s11: honest scale for the put/VIX candidate. The photograph's volatility items are not signed for the side bought,
so scan every one of the 411 conditions separately for calls and for puts (822 side-specific vetoes on c20_9y) and
ask how often the BEST of 822 looks as good as ours when returns are shuffled inside each day."""
import numpy as np
import pandas as pd
from common import book, conditions, perm_returns, describe

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 60)
c = book("c20_9y")
r = c.ret_pct.to_numpy()
conds = conditions(c)
pe = (c.rr == "PE").to_numpy()
rows, M = [], []
for label, it, op, th, mask in conds:
    for side, sm in (("PE", pe), ("CE", ~pe)):
        m = mask & sm
        d = describe(m, c)
        rows.append(dict(cond=f"{side} and {label}", **d))
        M.append(m)
# the natural-threshold candidates, appended so they get a family-wise p too
v5 = c.w_vix_chg5.astype(float).to_numpy()
for nm, m in (("PE and vix_chg5 < 0 [natural]", pe & (v5 < 0)), ("PE and vix_chg5 < -0.02 [grid]", pe & (v5 < -0.02))):
    rows.append(dict(cond=nm, **describe(m, c))); M.append(m)
T = pd.DataFrame(rows)
M = np.array(M, dtype=float)
P = perm_returns(c, 4000, 7)
sums = P @ M.T
obs = M @ r
mu, sd = sums.mean(axis=0), sums.std(axis=0)
sd[sd < 1e-9] = np.nan
Z = (sums - mu) / sd
zo = (obs - mu) / sd
T["z"] = np.round(zo, 2)
T["p_shuffle"] = [(sums[:, j] <= obs[j] + 1e-12).mean() for j in range(len(T))]
T["size_ok"] = (T.n >= 8) & (T.days >= 4)
T["shape_ok"] = T.size_ok & (T["mean"] < 0) & (T.win <= T.n / 3.0 + 1e-9)
elig = T.size_ok.to_numpy() & ~np.isnan(sd)
elig[-2:] = False                                           # the family is the 822 scanned ones
minz = np.nanmin(Z[:, elig], axis=1)
T["p_family"] = [float((minz <= zo[j] + 1e-12).mean()) if not np.isnan(zo[j]) else np.nan for j in range(len(T))]
print("side-specific conditions:", len(T) - 2, " size-ok:", int(elig.sum()), " with single p <= 0.05:", int((T.size_ok[:-2] & (T.p_shuffle[:-2] <= 0.05)).sum()),
      " expected by chance:", round(0.05 * elig.sum(), 1), " shape-ok:", int(T.shape_ok[:-2].sum()),
      " shape-ok with p <= 0.05:", int((T.shape_ok[:-2] & (T.p_shuffle[:-2] <= 0.05)).sum()))
print("5 % critical z of the best of the family:", round(float(np.quantile(minz, 0.05)), 2), " median best z under shuffling:", round(float(np.median(minz)), 2))
print("\nbest 25 by z:")
print(T[T.size_ok].sort_values("z").head(25)[["cond", "n", "days", "win", "lose", "sum", "mean", "kept_sum", "z", "p_shuffle", "p_family", "shape_ok"]].to_string(index=False))
print("\nthe two natural-threshold candidates:")
print(T.tail(2)[["cond", "n", "days", "win", "lose", "sum", "mean", "kept_sum", "z", "p_shuffle", "p_family"]].to_string(index=False))
T.to_csv(__file__.replace("s11_side_scan.py", "scan_side.csv"), index=False)
