"""13 Dec, flow specialist: shared loaders and maths. Reads research extracts only; writes nothing."""
import glob, os
import numpy as np
import pandas as pd
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PAN = os.path.join(ROOT, "research", "oiregime13dec", "out")
OPT = os.path.join(ROOT, "research", "itm5dec", "out")
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
N, M = 22501, 376
IDX = np.arange(0, N, 60)
DAYS = sorted(os.path.basename(p)[6:16] for p in glob.glob(os.path.join(PAN, "panel_*.npz")))
DISC = [d for d in DAYS if d <= "2026-11-20"]
HELD = [d for d in DAYS if d > "2026-11-20"]
MIN_YEAR = 1.0 / (365.0 * 24 * 60)
CR = 1e7


def ffill(a):
    a = np.asarray(a, float)
    ok = np.isfinite(a)
    ix = np.where(ok, np.arange(a.shape[0]).reshape((-1,) + (1,) * (a.ndim - 1)), 0)
    np.maximum.accumulate(ix, axis=0, out=ix)
    out = np.take_along_axis(a, ix, axis=0)
    out[~np.maximum.accumulate(ok, axis=0)] = np.nan
    return out


def panel(day):
    return np.load(os.path.join(PAN, f"panel_{day}.npz"), allow_pickle=True)


def flow(day):
    return np.load(os.path.join(OUT, f"flow_{day}.npz"), allow_pickle=True)


def minute():
    return pd.read_parquet(os.path.join(PAN, "minute.parquet"))


def theta_b76(F, K, T, iv):
    """Black-76 theta, r = 0, rupees per YEAR of calendar time (negative). Same for call and put."""
    with np.errstate(all="ignore"):
        d1 = (np.log(F / K) + 0.5 * iv * iv * T) / (iv * np.sqrt(T))
        return -F * norm.pdf(d1) * iv / (2.0 * np.sqrt(T))


def vega_b76(F, K, T, iv):
    with np.errstate(all="ignore"):
        d1 = (np.log(F / K) + 0.5 * iv * iv * T) / (iv * np.sqrt(T))
        return F * norm.pdf(d1) * np.sqrt(T)


def fwd_outcomes(F):
    """standard outcomes on one day's minute forward: move_h (h=5,15,30,60), range_30, eff_30. NaN past the close."""
    F = np.asarray(F, float)
    n = len(F)
    o = {}
    for h in (5, 15, 30, 60):
        v = np.full(n, np.nan)
        v[:n - h] = F[h:] - F[:n - h]
        o[f"move_{h}"] = v
    d = np.abs(np.diff(F, append=np.nan))
    rng = np.full(n, np.nan)
    eff = np.full(n, np.nan)
    for m in range(n - 30):
        w = F[m:m + 31]
        if np.isfinite(w).all():
            rng[m] = w.max() - w.min()
            p = d[m:m + 30].sum()
            eff[m] = abs(w[-1] - w[0]) / p if p > 0 else np.nan
    o["range_30"], o["eff_30"] = rng, eff
    return o


def trail(x, w):
    """sum over the last w rows ending at the row (causal); NaN counted as 0"""
    c = np.cumsum(np.nan_to_num(np.asarray(x, float)), axis=0)
    out = c.copy()
    out[w:] = c[w:] - c[:-w]
    return out


def boot_days(df, fn, n=1000, seed=7, col="day"):
    """day-cluster bootstrap: fn(frame) -> scalar/array; returns (point, lo2.5, hi97.5)"""
    rng = np.random.default_rng(seed)
    df = df.reset_index(drop=True)
    groups = [g.values for _, g in pd.Series(np.arange(len(df))).groupby(df[col].values)]
    pt = fn(df)
    bs = []
    for _ in range(n):
        pick = rng.integers(0, len(groups), len(groups))
        bs.append(fn(df.iloc[np.concatenate([groups[i] for i in pick])]))
    bs = np.array(bs, float)
    return pt, np.nanpercentile(bs, 2.5, axis=0), np.nanpercentile(bs, 97.5, axis=0)


def sign_test(x):
    """two-sided exact sign test p-value on the non-zero finite entries; returns (n_pos, n, p)"""
    from scipy.stats import binomtest
    x = np.asarray(x, float)
    x = x[np.isfinite(x) & (x != 0)]
    if len(x) == 0:
        return 0, 0, np.nan
    k = int((x > 0).sum())
    return k, len(x), binomtest(k, len(x), 0.5).pvalue


def boot_mean(day, x, n=2000, seed=7):
    """fast day-cluster bootstrap of a pooled mean: returns (mean, lo, hi, n_obs, n_days). NaN ignored."""
    day = np.asarray(day); x = np.asarray(x, float)
    ok = np.isfinite(x)
    day, x = day[ok], x[ok]
    if len(x) == 0:
        return np.nan, np.nan, np.nan, 0, 0
    u, inv = np.unique(day, return_inverse=True)
    s = np.bincount(inv, x); c = np.bincount(inv).astype(float)
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, len(u), (n, len(u)))
    b = s[pick].sum(1) / c[pick].sum(1)
    return x.mean(), np.percentile(b, 2.5), np.percentile(b, 97.5), len(x), len(u)


def boot_diff(day, x, grp, n=2000, seed=7):
    """day-cluster bootstrap of mean(x | grp) - mean(x | ~grp); returns (diff, lo, hi)"""
    day = np.asarray(day); x = np.asarray(x, float); grp = np.asarray(grp, bool)
    ok = np.isfinite(x)
    day, x, grp = day[ok], x[ok], grp[ok]
    if grp.sum() == 0 or (~grp).sum() == 0:
        return np.nan, np.nan, np.nan
    u, inv = np.unique(day, return_inverse=True)
    s1 = np.bincount(inv, x * grp, len(u)); c1 = np.bincount(inv, grp, len(u))
    s0 = np.bincount(inv, x * ~grp, len(u)); c0 = np.bincount(inv, ~grp, len(u))
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, len(u), (n, len(u)))
    with np.errstate(all="ignore"):
        b = s1[pick].sum(1) / c1[pick].sum(1) - s0[pick].sum(1) / c0[pick].sum(1)
    return x[grp].mean() - x[~grp].mean(), np.nanpercentile(b, 2.5), np.nanpercentile(b, 97.5)


def fmt(t):
    return f"{t[0]:+.2f} [{t[1]:+.2f},{t[2]:+.2f}]" + (" *" if np.isfinite(t[1]) and t[1] * t[2] > 0 else "")
