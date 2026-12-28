# common start of every script of agent 23: low priority, one thread, paths, small helpers
import os
os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
import ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
import math, csv, json, sys, time
from pathlib import Path
import numpy as np
ROOT = Path("D:/ApexOptions")
DOCS = ROOT / "docs"
PX = ROOT / "research/books25dec/px"
W = ROOT / "research/ui30/doc195/23_work"

def read(p, cols=None):
    with open(p, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            yield {k: r[k] for k in cols} if cols else r

def num(x, d=float("nan")):
    try:
        v = float(x)
        return v if math.isfinite(v) else d
    except Exception:
        return d

def day_range(vals, n=10000, seed=23, q=(2.5, 97.5)):
    """mean of day values and the range when whole days are drawn again"""
    v = np.asarray(vals, float)
    g = np.random.default_rng(seed)
    m = v[g.integers(0, len(v), (n, len(v)))].mean(1)
    return float(v.mean()), float(np.percentile(m, q[0])), float(np.percentile(m, q[1]))

def _power(nc, n):
    from scipy import stats
    return 1 - stats.nct.cdf(stats.t.ppf(.975, n - 1), n - 1, nc)
def need(mean, sd, pw=.8):
    """days until a true daily gain `mean` with day-to-day spread `sd` is found pw of the time (two-sided 5 %)"""
    if mean <= 0: return float("inf")
    z = {.8: 2.8016, .9: 3.2415}[pw]; n = max(3, int((z * sd / mean) ** 2) - 2)
    if n > 3000: return n
    while _power(mean / sd * math.sqrt(n), n) < pw: n += 1
    return n
def smallest(sd, n, pw=.8):
    """smallest true daily gain that n days find pw of the time"""
    from scipy.optimize import brentq
    return brentq(lambda nc: _power(nc, n) - pw, .5, 12) * sd / math.sqrt(n)
