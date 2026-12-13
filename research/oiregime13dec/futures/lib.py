"""13 Dec, futures desk: shared loader for the futures / basis study. Reads research/oiregime13dec/out only.

Adds to minute.parquet, per day and minute (all causal):
  fexp, tau_f     the monthly futures contract on tape that day and calendar years to its expiry (15:30 of the expiry day)
  disc            True on discovery days (<= 2026-11-20)
  roll_week       True when the futures contract has <= 4 trading sessions left (its OI is leaving for the next month)
Standard outcomes (COMMON.md) on F: move_5/15/30/60, range_30, eff_30 (same day only).
"""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "out")
LOT = 65
DISC_END = "2026-11-20"
SPOT_LAST = 363            # last minute (15:18) at which the cash index is trusted
# the monthly future on tape: read off data/instruments.json (Dec contract) and off the OI resets on 28 Oct and 25 Nov
FEXP = [("2026-10-27", "2026-10-27"), ("2026-11-23", "2026-11-23"), ("2026-12-31", "2026-12-29")]


def fut_expiry(day):
    for last, exp in FEXP:
        if day <= last:
            return exp
    raise ValueError(day)


def load():
    m = pd.read_parquet(os.path.join(OUT, "minute.parquet")).reset_index(drop=True)
    m["fexp"] = m.day.map(fut_expiry)
    d0 = pd.to_datetime(m.day) + pd.to_timedelta(9.25 * 60 + m.minute, unit="m")
    d1 = pd.to_datetime(m.fexp) + pd.Timedelta(hours=15.5)
    m["tau_f"] = (d1 - d0).dt.total_seconds() / (365.0 * 86400)
    # the cash index print jumps by tens to hundreds of points from 15:20:00 on every taped day up to 4 Dec (see
    # findings: s1b). Nothing that needs the cash index is read after 15:18.
    late = m.minute > SPOT_LAST
    for c in ("spot", "basis", "fwd_minus_spot"):
        m.loc[late, c] = np.nan
    m["disc"] = m.day <= DISC_END
    days = sorted(m.day.unique())
    left = {d: sum(1 for x in days if d <= x <= fut_expiry(d)) for d in days}          # sessions left incl. today (taped ones)
    m["sess_left"] = m.day.map(left)
    m["roll_week"] = (m.sess_left <= 4) & (m.fexp <= "2026-11-23")
    # standard outcomes on F
    for h in (5, 15, 30, 60):
        m[f"move_{h}"] = m.groupby("day").F.shift(-h) - m.F
    g = m.groupby("day").F
    fmax = g.transform(lambda x: x[::-1].rolling(30, min_periods=30).max()[::-1].shift(-1))
    fmin = g.transform(lambda x: x[::-1].rolling(30, min_periods=30).min()[::-1].shift(-1))
    m["range_30"] = np.maximum(fmax, m.F) - np.minimum(fmin, m.F)
    ad = g.diff().abs()
    path = ad.groupby(m.day).transform(lambda x: x[::-1].rolling(30, min_periods=30).sum()[::-1].shift(-1))
    m["eff_30"] = m.move_30.abs() / path.where(path > 0)
    return m


def aux(day):
    return np.load(os.path.join(OUT, f"aux_{day}.npz"), allow_pickle=True)


def ffill(a):
    a = np.asarray(a, float)
    ok = np.isfinite(a)
    ix = np.where(ok, np.arange(a.shape[0]).reshape((-1,) + (1,) * (a.ndim - 1)), 0)
    np.maximum.accumulate(ix, axis=0, out=ix)
    out = np.take_along_axis(a, ix, axis=0)
    out[~np.maximum.accumulate(ok, axis=0)] = np.nan
    return out


def boot_days(per_day, n=4000, seed=7):
    """mean of a per-day statistic with a day-bootstrap 90 % interval; per_day = 1-d array (NaN dropped)"""
    x = np.asarray(per_day, float)
    x = x[np.isfinite(x)]
    if len(x) < 3:
        return (float(np.mean(x)) if len(x) else np.nan, np.nan, np.nan, len(x))
    r = np.random.default_rng(seed)
    b = x[r.integers(0, len(x), (n, len(x)))].mean(1)
    return float(x.mean()), float(np.percentile(b, 5)), float(np.percentile(b, 95)), len(x)


def sign_test(x):
    """two-sided exact sign test p on a per-day statistic"""
    from scipy.stats import binomtest
    x = np.asarray(x, float)
    x = x[np.isfinite(x) & (x != 0)]
    if len(x) == 0:
        return np.nan, 0, 0
    k = int((x > 0).sum())
    return float(binomtest(k, len(x), 0.5).pvalue), k, len(x)


def fmt(t):
    mu, lo, hi, n = t
    return f"{mu:+.2f} [{lo:+.2f},{hi:+.2f}] n={n}"
