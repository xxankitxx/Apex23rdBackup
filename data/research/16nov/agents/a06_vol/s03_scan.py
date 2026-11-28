"""s03: the univariate scan on c20_9y. 44 volatility items, 10 thresholds each (numeric) or each value (categorical).
For every condition: what it blocks, the z against a random within-day veto, and whether it meets the size part of the
bar. Then the family-wise test: how often does the BEST of all these conditions look this good when returns are
shuffled inside each day (max-statistic permutation)."""
import numpy as np
import pandas as pd
from common import lab, book, conditions, day_stats, z_within_day, perm_returns, describe

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600); pd.set_option("display.max_colwidth", 60)

c = book("c20_9y")
ds = day_stats(c)
conds = conditions(c)
print("c20_9y trades", len(c), " conditions in the scan:", len(conds))
rows = []
M = []
for label, it, op, th, mask in conds:
    d = describe(mask, c)
    obs, mu, z = z_within_day(mask, c, ds)
    rows.append(dict(cond=label, item=it, **d, exp_sum=round(mu, 1), z=round(z, 2)))
    M.append(mask)
T = pd.DataFrame(rows)
M = np.array(M, dtype=float)
# eligibility by the size part of the bar
T["size_ok"] = (T.n >= 8) & (T.days >= 4)
T["bar_shape"] = T.size_ok & (T["mean"] < 0) & (T.win <= T.n / 3.0 + 1e-9)
# within-day permutation of returns: null distribution of z for each condition and of the min z over the family
P = perm_returns(c, n_perm=5000, seed=7)
sums = P @ M.T                                          # perm x cond
mu = np.array([z_within_day(m.astype(bool), c, ds)[1] for m in M])
obs = np.array([c.ret_pct.to_numpy()[m.astype(bool)].sum() for m in M])
sd = sums.std(axis=0)
sd[sd == 0] = np.nan
Z = (sums - mu) / sd
zobs = (obs - mu) / sd
T["p_shuffle"] = [(sums[:, j] <= obs[j] + 1e-12).mean() for j in range(len(conds))]
elig = T.size_ok.to_numpy() & ~np.isnan(sd)
minz_null = np.nanmin(Z[:, elig], axis=1)
T["p_family"] = [float((minz_null <= zobs[j] + 1e-12).mean()) if elig[j] else np.nan for j in range(len(conds))]
T.to_csv(__file__.replace("s03_scan.py", "scan_c20_9y.csv"), index=False)

print("\nconditions meeting size (>= 8 trades, >= 4 days):", int(T.size_ok.sum()))
print("of those, blocked mean < 0 and winners <= 1/3:", int(T.bar_shape.sum()))
print("of those, single-test shuffle p <= 0.05:", int((T.bar_shape & (T.p_shuffle <= 0.05)).sum()))
print("expected by chance at 5 % among size-ok conditions:", round(0.05 * T.size_ok.sum(), 1))
print("size-ok conditions with single p <= 0.05 (any shape):", int((T.size_ok & (T.p_shuffle <= 0.05)).sum()),
      " and on the WINNER side (p >= 0.95):", int((T.size_ok & (T.p_shuffle >= 0.95)).sum()))
print("\nbest 30 by z (most loss removed against a random within-day veto):")
print(T[T.size_ok].sort_values("z").head(30).drop(columns=["item"]).to_string(index=False))
print("\nworst 15 (these conditions pick WINNERS; the mirror image, for scale):")
print(T[T.size_ok].sort_values("z").tail(15).drop(columns=["item"]).to_string(index=False))
print("\nfamily-wise: the best condition's z is", round(float(np.nanmin(zobs[elig])), 2),
      "; share of shuffles whose best condition is at least as good:", round(float((minz_null <= np.nanmin(zobs[elig])).mean()), 3))
print("5 % critical value of the family's best z:", round(float(np.quantile(minz_null, 0.05)), 2))
