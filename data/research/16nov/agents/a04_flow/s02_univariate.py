"""s02: does any flow / OI / futures-book item rank the winners above the losers of c20_9y?

For every numeric item: Spearman rho with ret_pct (pooled), the same after ranking INSIDE each day (removes the day
effect), the AUC of win vs loss, and a permutation p (ret shuffled inside each day, 4,000 times, two-sided on the
within-day rho). Done on all c20_9y trades and on the two entry modes (EXP brk = expiry days, NORM pb = other days).
Then the same within-day rho on the siblings, the twins, and on every NON-c20 book as an independent population.
"""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, rankdata

import flowlib as F

pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 500)

df = F.data()
ITEMS = F.NUM + F.DERIVED
rng = np.random.default_rng(11)


def within_rank(g, col):
    """rank of col and of ret inside each day, centred; days with < 3 valid trades are dropped."""
    xs, ys = [], []
    for _, q in g.groupby("day"):
        q = q[q[col].notna()]
        if len(q) < 3:
            continue
        xs.append((rankdata(q[col]) - (len(q) + 1) / 2) / len(q))
        ys.append((rankdata(q["ret_pct"]) - (len(q) + 1) / 2) / len(q))
    if not xs:
        return None, None
    return np.concatenate(xs), np.concatenate(ys)


def wd_rho(g, col, n_perm=0):
    """within-day rank correlation; permutation p = ret ranks shuffled inside each day (vectorised)."""
    xs, ys = [], []
    for _, q in g.groupby("day"):
        q = q[q[col].notna()]
        if len(q) < 3:
            continue
        xs.append((rankdata(q[col]) - (len(q) + 1) / 2) / len(q))
        ys.append((rankdata(q["ret_pct"]) - (len(q) + 1) / 2) / len(q))
    if not xs:
        return np.nan, np.nan, 0
    x, y = np.concatenate(xs), np.concatenate(ys)
    if len(x) < 8 or x.std() == 0 or y.std() == 0:
        return np.nan, np.nan, 0
    rho = float(np.corrcoef(x, y)[0, 1])
    p = np.nan
    if n_perm:
        Y = np.empty((n_perm, len(y)))
        k = 0
        for yd in ys:
            n = len(yd)
            Y[:, k:k + n] = yd[np.argsort(rng.random((n_perm, n)), axis=1)]
            k += n
        xc = x - x.mean()
        Yc = Y - Y.mean(axis=1, keepdims=True)
        r2 = (Yc @ xc) / (np.sqrt((Yc ** 2).sum(axis=1)) * np.sqrt((xc ** 2).sum()))
        p = float((np.abs(r2) >= abs(rho) - 1e-12).mean())
    return rho, p, len(x)


def auc(g, col):
    q = g[g[col].notna()]
    w, l = q.loc[q.ret_pct > 0, col].to_numpy(float), q.loc[q.ret_pct <= 0, col].to_numpy(float)
    if len(w) < 3 or len(l) < 3:
        return np.nan
    r = rankdata(np.concatenate([w, l]))
    return float((r[:len(w)].sum() - len(w) * (len(w) + 1) / 2) / (len(w) * len(l)))


y = F.book("c20_9y")
print(f"c20_9y: {len(y)} trades, EXP {int((y['mode'] == 'EXP').sum())}, NORM {int((y['mode'] == 'NORM').sum())}")
rows = []
for it in ITEMS:
    c = "w_" + it
    q = y[y[c].notna()]
    rho_all = spearmanr(q[c], q["ret_pct"]).statistic if len(q) > 5 else np.nan
    r_wd, p_wd, n_wd = wd_rho(y, c, 4000)
    r = {"item": it, "n": len(q), "rho": rho_all, "auc": auc(y, c), "rho_wd": r_wd, "p_wd": p_wd, "n_wd": n_wd}
    for mode in ("EXP", "NORM"):
        g = y[y["mode"] == mode]
        qq = g[g[c].notna()]
        r[f"rho_{mode}"] = spearmanr(qq[c], qq["ret_pct"]).statistic if len(qq) > 5 else np.nan
        r[f"auc_{mode}"] = auc(g, c)
    rows.append(r)
T = pd.DataFrame(rows).round(3)
print(T.sort_values("p_wd").to_string())
print(f"\nitems with within-day permutation p <= 0.05: {int((T.p_wd <= 0.05).sum())} of {len(T)} (chance expects {0.05 * len(T):.1f}); "
      f"p <= 0.10: {int((T.p_wd <= 0.10).sum())} (chance {0.10 * len(T):.1f})")
print("same sign of rho in EXP and NORM modes:", int((np.sign(T.rho_EXP) == np.sign(T.rho_NORM)).sum()), "of", len(T))

# ── the same within-day rho on other populations ─────────────────────────────────────────────────────────────────────
pops = {"sibs_live4": F.book(["c20_9s", "c20_9v", "c20_9x", "c20_9t"]), "sibs_old3": F.book(["c20_8x", "c20_9e", "c20_9h"]),
        "fx_twin": F.book("fx_c20_9y"),
        "non_c20": df[~df.family.isin(["c20", "c20_twin", "account", "raw", "control", "straddle"])]}
rows = []
for it in ITEMS:
    c = "w_" + it
    r = {"item": it, "c20_9y": T.set_index("item").loc[it, "rho_wd"]}
    for name, g in pops.items():
        if name == "non_c20":
            # rank inside day AND book, so that one book's style does not drive it (vectorised)
            q = g.loc[g[c].notna(), ["day", "book", c, "ret_pct"]]
            gb = q.groupby(["day", "book"])
            n = gb[c].transform("size")
            xr = (gb[c].rank() - (n + 1) / 2) / n
            yr = (gb["ret_pct"].rank() - (n + 1) / 2) / n
            ok = (n >= 4).to_numpy()
            r[name] = float(np.corrcoef(xr[ok], yr[ok])[0, 1]) if ok.sum() > 20 else np.nan
            r["n_non_c20"] = int(ok.sum())
        else:
            r[name] = wd_rho(g, c)[0]
    rows.append(r)
P = pd.DataFrame(rows).round(3)
print("\nwithin-day rank correlation with the trade's return, by population (non_c20: ranked inside day and book):")
print(P.to_string())
print("\ncorrelation of the c20_9y column with the others across the items:")
print(P[["c20_9y", "sibs_live4", "sibs_old3", "fx_twin", "non_c20"]].corr().round(2).to_string())
T.to_csv("s02_univariate.csv", index=False)
P.to_csv("s02_populations.csv", index=False)
