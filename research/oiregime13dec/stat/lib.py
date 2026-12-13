"""13 Dec, statistician's study: shared loaders and helpers (read-only on ../out; never opens trades).

    from lib import *

minute table with F repaired at minute 0 (first reading carried back one minute on the 23 days where the forward is
missing at 09:15:00), the discovery / held-back split, day-clustered helpers and Benjamini-Hochberg.
"""
import os, sys, json
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "out")
LAST_DISC = "2026-11-20"
RNG = np.random.default_rng(13122026)


def load_minute():
    m = pd.read_parquet(os.path.join(OUT, "minute.parquet")).reset_index(drop=True)
    m["F_raw_nan"] = m.F.isna()
    m["F"] = m.groupby("day").F.transform(lambda s: s.ffill().bfill(limit=1))
    m["r"] = m.groupby("day").F.diff()                       # points, minute m = F[m]-F[m-1]; NaN at minute 0
    m["disc"] = m.day <= LAST_DISC
    return m


def days_of(m):
    d = m.groupby("day").agg(exp=("expiry_day", "max"), disc=("disc", "max")).reset_index()
    return d


def bh(p, q=0.10):
    """Benjamini-Hochberg: returns (adjusted q-values, reject mask) for an array of p (NaN kept as NaN)."""
    p = np.asarray(p, float)
    ok = np.isfinite(p)
    n = ok.sum()
    adj = np.full(len(p), np.nan)
    if n == 0:
        return adj, np.zeros(len(p), bool)
    idx = np.where(ok)[0][np.argsort(p[ok])]
    ranked = p[idx] * n / np.arange(1, n + 1)
    ranked = np.minimum.accumulate(ranked[::-1])[::-1]
    adj[idx] = np.minimum(ranked, 1.0)
    return adj, (adj <= q)


def cluster_t(per_day):
    """one number a day -> mean, standard error, t, two-sided p (Student, n-1), n, share of days positive"""
    from scipy import stats
    x = np.asarray(per_day, float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 3:
        return dict(mean=np.nan, se=np.nan, t=np.nan, p=np.nan, n=n, pos=np.nan)
    se = x.std(ddof=1) / np.sqrt(n)
    t = x.mean() / se if se > 0 else np.nan
    return dict(mean=x.mean(), se=se, t=t, p=2 * stats.t.sf(abs(t), n - 1), n=n, pos=(x > 0).mean())


def mde(sd_day, n, alpha=0.05, power=0.8):
    """smallest true mean of a per-day statistic detectable with the given power by a two-sided t test on n days"""
    from scipy import stats
    return (stats.t.ppf(1 - alpha / 2, n - 1) + stats.t.ppf(power, n - 1)) * sd_day / np.sqrt(n)


def boot_days(per_day, B=4000, rng=None):
    """bootstrap over days of the mean of a per-day statistic: (lo, hi) 95 %"""
    rng = rng or np.random.default_rng(1)
    x = np.asarray(per_day, float)
    x = x[np.isfinite(x)]
    if len(x) < 3:
        return (np.nan, np.nan)
    bs = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return tuple(np.percentile(bs, [2.5, 97.5]))


def hhmm(minute):
    t = 9 * 60 + 15 + int(minute)
    return f"{t // 60:02d}:{t % 60:02d}"
