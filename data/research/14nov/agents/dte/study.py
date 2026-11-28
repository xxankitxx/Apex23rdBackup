"""Fast event studies on the FOUND cache (tuning data only). Real 1-minute option closes for the option return proxy."""
import sys, pickle
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
from apex import fastlab as FL

C = pickle.load(open(r"D:\ApexOptions\data\research\14nov\agents\dte\found_cache.pkl", "rb"))
HALF = 0.0011
YEAR_S = FL.YEAR_S


def strike(c, i, side, dt=0.52):
    F = float(c["fwd"][i])
    if not np.isfinite(F):
        return None
    T = max(c["T0"] - i / YEAR_S, 60.0 / YEAR_S)
    Ks = (np.floor(F / 50.0) * 50.0 + 50.0 * np.arange(-6, 7)).astype(float)
    dl, _, _ = FL.greeks(F, Ks, T, c["iv"], side == "CE")
    ad = np.abs(dl); ok = ad >= 0.52
    if not ok.any():
        return None
    return int(Ks[int(np.argmin(np.where(ok, np.abs(ad - dt), 9.0)))])


def opt_ret(c, i, side, H, dt=0.52):
    """buy at the close of the decision minute (+half spread), sell H minutes later at the close (-half spread), %."""
    K = strike(c, i, side, dt)
    if K is None:
        return np.nan
    s = c["opt"].get((K, side))
    if s is None:
        return np.nan
    m = (i - 59) // 60
    m2 = min(m + H, 374)
    e, x = s[m], s[m2]
    if not (e == e and x == x and e > 0):
        return np.nan
    return 100.0 * (x * (1 - HALF) / (e * (1 + HALF)) - 1.0)


def fwd_move(c, i, H):
    fs = c["fs"]
    j = min(i + 60 * H, len(fs) - 1)
    return float(fs[j] - fs[i])


def days_by(dte=None):
    return [d for d in sorted(C) if dte is None or C[d]["dte"] == dte]


def tstat(x):
    x = np.asarray([v for v in x if v == v])
    if len(x) < 3:
        return np.nan
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))
