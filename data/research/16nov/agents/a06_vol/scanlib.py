"""the scan of common.conditions() on any trade list, with the family-wise (max-statistic) within-day permutation."""
import numpy as np
import pandas as pd
from common import conditions, day_stats, z_within_day, perm_returns, describe


def scan(c, n_perm=3000, seed=7, min_n=8, min_days=4):
    c = c.reset_index(drop=True)
    ds = day_stats(c)
    conds = conditions(c)
    r = c.ret_pct.to_numpy()
    rows, M = [], []
    for label, it, op, th, mask in conds:
        d = describe(mask, c)
        rows.append(dict(cond=label, item=it, op=op, th=th, **d))
        M.append(mask)
    T = pd.DataFrame(rows)
    M = np.array(M, dtype=float)
    P = perm_returns(c, n_perm=n_perm, seed=seed)
    sums = P @ M.T
    obs = M @ r
    mu = sums.mean(axis=0)
    sd = sums.std(axis=0)
    sd[sd < 1e-9] = np.nan
    Z = (sums - mu) / sd
    T["z"] = np.round((obs - mu) / sd, 2)
    T["p_shuffle"] = [(sums[:, j] <= obs[j] + 1e-12).mean() for j in range(len(conds))]
    T["size_ok"] = (T.n >= min_n) & (T.days >= min_days)
    T["shape_ok"] = T.size_ok & (T["mean"] < 0) & (T.win <= T.n / 3.0 + 1e-9)
    elig = T.size_ok.to_numpy() & ~np.isnan(sd)
    out = {"n_cond": len(conds), "n_size_ok": int(elig.sum())}
    if elig.any():
        minz = np.nanmin(Z[:, elig], axis=1)
        zo = ((obs - mu) / sd)
        T["p_family"] = [float((minz <= zo[j] + 1e-12).mean()) if elig[j] else np.nan for j in range(len(conds))]
        out.update(best_z=round(float(np.nanmin(zo[elig])), 2), p_family_best=round(float((minz <= np.nanmin(zo[elig]) + 1e-12).mean()), 3),
                   crit5=round(float(np.quantile(minz, 0.05)), 2), n_p05=int((T.size_ok & (T.p_shuffle <= 0.05)).sum()),
                   n_p95=int((T.size_ok & (T.p_shuffle >= 0.95)).sum()), n_shape=int(T.shape_ok.sum()),
                   n_shape_p05=int((T.shape_ok & (T.p_shuffle <= 0.05)).sum()))
    return T, out
