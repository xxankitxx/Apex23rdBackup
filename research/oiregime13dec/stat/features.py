"""Price-only baseline features, standard outcomes and the modelling table (used by s3a, s3b, s3c, s5).

Everything in PRICE is computed from F and the clock alone, known at minute m. lvl = sigma / clock-shape is the causal
one-minute volatility level of the day (points). Outcomes follow COMMON.md; the *_s versions are divided by
lvl x sqrt(h) so that days of different volatility can be pooled.
"""
from lib import *

PRICE = ["ret5", "ret15", "ret30", "ret60", "lrv15", "lrv30", "peff30", "pos_rng", "rng_sofar", "from_open",
         "tod", "tod2", "round_s", "round_a", "cus_up", "cus_dn", "hmm_p_active"]


def table():
    pc = pd.read_parquet(os.path.join(HERE, "price_causal.parquet"))
    oi = pd.read_parquet(os.path.join(HERE, "oi_state.parquet"))
    m = load_minute()[["day", "minute", "expiry_day", "disc", "after_gap", "blackout"]]
    t = m.merge(pc, on=["day", "minute"]).merge(oi.drop(columns=["F", "expiry_day", "disc", "after_gap"]), on=["day", "minute"])
    d = t[t.disc & (t.minute > 0)]
    prof = np.sqrt(d.assign(r2=d.r ** 2).groupby("minute").r2.mean()).reindex(range(376))
    prof = prof.rolling(15, center=True, min_periods=3).median().bfill().ffill()
    prof = prof / np.sqrt((prof ** 2).mean())
    t["lvl"] = t.sigma / t.minute.map(prof)
    out = []
    for day, g in t.groupby("day", sort=True):
        g = g.copy(); F = g.F.values; n = len(F); lvl = g.lvl.values
        r = np.r_[0.0, np.diff(F)]; ar = np.abs(r); car = np.cumsum(ar); cr2 = np.cumsum(r * r)
        idx = np.arange(n)
        def back(w):
            j = np.maximum(idx - w, 0); return F - F[j], np.maximum(idx - j, 1), car - car[j], cr2 - cr2[j]
        for w in (5, 15, 30, 60):
            mv, k, _, _ = back(w); g[f"ret{w}"] = mv / (lvl * np.sqrt(k))
        for w in (15, 30):
            mv, k, pa, s2 = back(w); g[f"lrv{w}"] = np.log(np.sqrt(s2 / k) / lvl + 0.05)
        mv, k, pa, _ = back(30); g["peff30"] = np.where(pa > 0, np.abs(mv) / np.where(pa > 0, pa, 1), 0.0)
        hi = np.maximum.accumulate(F); lo = np.minimum.accumulate(F)
        g["pos_rng"] = np.where(hi > lo, (F - lo) / np.where(hi > lo, hi - lo, 1), 0.5)
        g["rng_sofar"] = (hi - lo) / (lvl * np.sqrt(np.maximum(idx, 1)))
        g["from_open"] = (F - F[0]) / (lvl * np.sqrt(np.maximum(idx, 1)))
        g["tod"] = idx / 375.0; g["tod2"] = g.tod ** 2
        x = np.mod(F, 100.0); g["round_s"] = np.where(x > 50, x - 100, x) / 50.0; g["round_a"] = np.abs(g.round_s)
        g["hmm_p_active"] = g.hmm_p1.fillna(0.5)
        # outcomes
        for h in (5, 15, 30, 60):
            f = np.full(n, np.nan); f[:n - h] = F[h:] - F[:n - h]
            g[f"move_{h}"] = f; g[f"move_{h}_s"] = f / (lvl * np.sqrt(h))
        rg = np.full(n, np.nan); ef = np.full(n, np.nan)
        for i in range(n - 30):
            w_ = F[i:i + 31]; rg[i] = w_.max() - w_.min()
            p = car[i + 30] - car[i]; ef[i] = abs(F[i + 30] - F[i]) / p if p > 0 else np.nan
        g["range_30"] = rg; g["lrange_30_s"] = np.log(rg / (lvl * np.sqrt(30)) + 0.05); g["eff_30"] = ef
        out.append(g)
    return pd.concat(out).reset_index(drop=True)


def zfit(X):
    mu = np.nanmean(X, 0); sd = np.nanstd(X, 0); sd[~(sd > 0)] = 1.0
    return mu, sd


def ridge_fit(X, y, alpha):
    """ridge with an unpenalised intercept; X already standardised"""
    xm = X.mean(0); ym = y.mean()
    A = X - xm
    b = np.linalg.solve(A.T @ A + alpha * np.eye(X.shape[1]), A.T @ (y - ym))
    return b, ym - xm @ b


def ridge_lodo(X, y, days, alphas):
    """leave-one-day-out predictions for each alpha -> (best alpha by pooled squared error, predictions at the best)"""
    ud = np.unique(days); P = np.zeros((len(alphas), len(y)))
    for d in ud:
        te = days == d
        for i, a in enumerate(alphas):
            b, c = ridge_fit(X[~te], y[~te], a); P[i, te] = X[te] @ b + c
    sse = ((P - y[None]) ** 2).sum(1); j = int(np.argmin(sse))
    return alphas[j], P[j]
