"""13 Dec, dealer angle: shared formulas and loaders. Black-76 on the parity forward F, r = 0, smile iv per strike.

    d1 = [ln(F/K) + s^2 T/2] / (s sqrt T),   d2 = d1 - s sqrt T,   phi = standard normal density
    delta_call = N(d1), delta_put = N(d1) - 1
    gamma  = phi(d1) / (F s sqrt T)            (same for call and put)        delta per index point
    charm  = d(delta)/dt = phi(d1) d2 / (2T)   (same for call and put, r=0)   delta per YEAR of calendar time
    vanna  = d(delta)/d(s) = -phi(d1) d2 / s   (same for call and put)        delta per 1.00 of volatility
All open interest is in UNITS (shares); 1 futures lot = 65 units. Nothing here reads the trades.
"""
import os
import numpy as np
import pandas as pd
from scipy.special import ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "out")
LOT = 65.0
YEAR_MIN = 525600.0
T_FLOOR = 1.0 / YEAR_MIN
DISCOVERY_LAST = "2026-11-20"
HOLIDAYS = {"2026-10-20", "2026-11-10", "2026-11-24"}          # weekdays with no session inside the window


def days():
    m = pd.read_parquet(os.path.join(OUT, "minute.parquet"), columns=["day"])
    return sorted(m.day.unique())


def panel(day):
    return np.load(os.path.join(OUT, f"panel_{day}.npz"), allow_pickle=True)


def phi(x):
    return np.exp(-0.5 * x * x) / np.sqrt(2 * np.pi)


def greeks(F, K, T, s):
    """returns delta_call, gamma, charm (per year), vanna (per 1.00 vol); broadcasting; NaN where s is NaN"""
    T = np.maximum(T, T_FLOOR)
    v = s * np.sqrt(T)
    d1 = (np.log(F / K) + 0.5 * v * v) / v
    d2 = d1 - v
    p = phi(d1)
    return ndtr(d1), p / (F * v), p * d2 / (2 * T), -p * d2 / s


def gamma_at(X, K, T, s):
    """gamma of strike K (smile iv s held at the strike: sticky strike) if the forward stood at X. X [nx,1], K [1,nk]"""
    T = np.maximum(T, T_FLOOR)
    v = s * np.sqrt(T)
    d1 = (np.log(X / K) + 0.5 * v * v) / v
    return phi(d1) / (X * v)


def sessions_left_after(day, expiry):
    """trading sessions strictly after `day` up to and including the expiry day"""
    d = pd.bdate_range(pd.Timestamp(day) + pd.Timedelta(days=1), pd.Timestamp(expiry))
    return sum(1 for x in d if x.strftime("%Y-%m-%d") not in HOLIDAYS)


def boot_days(df, stat, n=2000, seed=7, daycol="day"):
    """day-clustered bootstrap: resample whole days with replacement; returns (point, lo2.5, hi97.5)"""
    rng = np.random.default_rng(seed)
    groups = [g for _, g in df.groupby(daycol)]
    pt = stat(df)
    out = []
    for _ in range(n):
        ix = rng.integers(0, len(groups), len(groups))
        out.append(stat(pd.concat([groups[i] for i in ix])))
    out = np.array(out, float)
    return pt, np.nanpercentile(out, 2.5), np.nanpercentile(out, 97.5)


def sign_test(x):
    """two-sided binomial sign test on the nonzero finite entries: returns n_pos, n, p"""
    from scipy.stats import binomtest
    x = np.asarray(x, float)
    x = x[np.isfinite(x) & (x != 0)]
    if len(x) == 0:
        return 0, 0, np.nan
    k = int((x > 0).sum())
    return k, len(x), binomtest(k, len(x), 0.5).pvalue
