"""s02: do winners and losers of c20_9y differ on any pricing item or on the buyer's mathematics?

For every item: Spearman correlation with the trade result, AUC (chance a random winner has a higher value than a
random loser), and a WITHIN-DAY permutation p-value (results shuffled inside each day, 4,000 times), so that an item
that merely tells expiry days from normal days gets no credit. Three samples: all 88 trades, the 56 expiry-day
trades, the 32 normal-day trades. Counts how many items reach p < 0.05 against the number expected by chance.
"""
import sys
import numpy as np
import pandas as pd
from scipy.stats import rankdata

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a01_greeks")
import gk

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
BOOK = sys.argv[1] if len(sys.argv) > 1 else "c20_9y"
d = gk.load()
y = d[d.book == BOOK].reset_index(drop=True)
ITEMS = [gk.col(c) for c in gk.RAW + gk.MKT] + gk.MATH
ITEMS = [c for c in ITEMS if c in y.columns]
rng = np.random.default_rng(7)


def scan(sub, label, n_perm=2000):
    rows = []
    days = sub["day"].values
    ret = sub["ret_pct"].values.astype(float)
    win = ret > 0
    idx_by_day = [np.where(days == dd)[0] for dd in np.unique(days)]
    # pre-draw permutations of ret (within day)
    perms = np.empty((n_perm, len(ret)))
    for k in range(n_perm):
        p = ret.copy()
        for ix in idx_by_day:
            p[ix] = ret[rng.permutation(ix)]
        perms[k] = p
    cache = {}
    for c in ITEMS:
        x = pd.to_numeric(sub[c], errors="coerce").values.astype(float)
        ok = np.isfinite(x)
        n = int(ok.sum())
        if n < 20 or np.nanstd(x) == 0:
            rows.append((c, n, np.nan, np.nan, np.nan, np.nan, np.nan, np.nan, np.nan)); continue
        xr = rankdata(x[ok]); rr = rankdata(ret[ok])
        rho = np.corrcoef(xr, rr)[0, 1]
        key = ok.tobytes()
        if key not in cache:                       # ranks of the shuffled results, once per pattern of missing values
            pr = rankdata(perms[:, ok], axis=1)
            cache[key] = (pr - pr.mean(axis=1, keepdims=True)) / pr.std(axis=1, keepdims=True)
        prz = cache[key]
        xz = (xr - xr.mean()) / xr.std()
        rhos = prz @ xz / len(xz)
        p = float((np.abs(rhos) >= abs(rho) - 1e-12).mean())
        w, l = x[ok & win], x[ok & ~win]
        auc = (rankdata(np.r_[w, l])[:len(w)].sum() - len(w) * (len(w) + 1) / 2) / (len(w) * len(l)) if len(w) and len(l) else np.nan
        rows.append((c, n, int(pd.Series(days[ok]).nunique()), round(rho, 3), round(p, 4), round(auc, 3), round(np.median(w), 3),
                     round(np.median(l), 3), round(float(rhos.std()), 3)))
    out = pd.DataFrame(rows, columns=["item", "n", "days", "rho", "p_within_day", "auc_win", "med_winners", "med_losers", "rho_null_sd"])
    out = out.sort_values("p_within_day")
    k = int((out.p_within_day < 0.05).sum()); m = int(out.p_within_day.notna().sum())
    print(f"\n=== {BOOK} / {label}: {len(sub)} trades ({int(win.sum())} winners), {sub.day.nunique()} days; {m} items tested, "
          f"{k} with p < 0.05 (chance expects {0.05 * m:.1f}), {int((out.p_within_day < 0.01).sum())} with p < 0.01 (chance {0.01 * m:.1f})")
    print(out.head(22).to_string(index=False))
    return out


a = scan(y, "all days")
e = scan(y[y.exp], "expiry days")
n = scan(y[~y.exp], "normal days")
m = a.merge(e[["item", "rho", "p_within_day"]], on="item", suffixes=("", "_exp")).merge(
    n[["item", "rho", "p_within_day"]].rename(columns={"rho": "rho_norm", "p_within_day": "p_norm"}), on="item")
m.to_csv(rf"D:\ApexOptions\data\research\16nov\agents\a01_greeks\out_s02_{BOOK}.csv", index=False)
print("\nfull table (all items), sorted by the all-days p:")
print(m[["item", "n", "rho", "p_within_day", "auc_win", "med_winners", "med_losers", "rho_exp", "p_within_day_exp", "rho_norm", "p_norm"]].to_string(index=False))
same = m[(np.sign(m.rho_exp) == np.sign(m.rho_norm)) & (m.p_within_day < 0.10)]
print("\nitems with p < 0.10 on all days AND the same sign on expiry and normal days:")
print(same[["item", "rho", "p_within_day", "rho_exp", "p_within_day_exp", "rho_norm", "p_norm"]].to_string(index=False))
