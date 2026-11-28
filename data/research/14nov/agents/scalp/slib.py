"""scalp shared helpers: causal features from the smoothed forward fs (rows <= i only)."""
import sys
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
from apex import fastlab as FL
N = FL.N
SESS = 22500.0


def sig_of(em, L):
    """one-sigma move over L seconds implied by the day's em (points)."""
    return em * np.sqrt(L / SESS)


def edges(up, dn, gap):
    """first row of each True stretch, at most one per gap seconds per side."""
    out = []; last = {1: -10 ** 9, -1: -10 ** 9}
    for sg, m in ((1, up), (-1, dn)):
        m = np.asarray(m, bool)
        w = np.flatnonzero(m & ~np.r_[False, m[:-1]])
        for i in w:
            if i - last[sg] >= gap:
                out.append((int(i), sg)); last[sg] = int(i)
    return sorted(out)


def ema_fast(x, tau):
    """causal EMA via lfilter-free recursion (vectorised enough): NaNs carried."""
    return FL.ema(x, tau)


def feats(fs, em):
    """dict of causal per-second features."""
    F = {}
    for L in (30, 60, 120, 180, 300, 600, 900, 1800, 3600):
        F[f"m{L}"] = FL.lagdiff(fs, L)
        F[f"z{L}"] = F[f"m{L}"] / sig_of(em, L)
    for W in (300, 900, 1800, 3600):
        hi, lo = FL.roll_ext(fs, W)
        F[f"hi{W}"], F[f"lo{W}"] = hi, lo
    d15 = np.abs(FL.lagdiff(fs, 15))
    for W in (900, 1800, 3600):
        path = FL.roll_sum(d15, W) / 15.0
        F[f"er{W}"] = np.abs(FL.lagdiff(fs, W)) / np.where(path > 0, path, np.nan)
    return F
