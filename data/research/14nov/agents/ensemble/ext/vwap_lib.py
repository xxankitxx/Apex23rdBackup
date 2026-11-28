"""vwap_lib: the session VWAP of the Nifty future, per second, causal (row i uses rows <= i only).

Price = the session's own forward D["fwd"] (forward-filled), so VWAP distance is measured in the same units the rules
trade. Weights = the future's traded volume per second:
  * broker 1-second future files (hist1s, every non-recorded session): the file's per-second volume;
  * recorded sessions: the recorded cumulative day volume (fvol), running max, differenced, clipped at 0;
  * neither: equal weights (a TWAP), flagged as such.
Also returns the volume-weighted standard deviation of price around VWAP (the classic VWAP band) and a realised-vol
scale (sqrt of the sum of squared 60-s forward changes so far), both causal."""
import os, sys, json
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
from apex import fastlab as FL
import hist1s

N = FL.N
_FE = None
_CACHE = {}


def _fut_expiry():
    global _FE
    if _FE is None:
        p = os.path.join(hist1s.OUT, "fut_expiry.json")
        _FE = json.load(open(p)) if os.path.exists(p) else {}
    return _FE


def volume(day):
    """per-second traded volume of the future, or None."""
    e = _fut_expiry().get(day)
    p = os.path.join(hist1s.OUT, f"fut_{e}_x_0_{day}.parquet") if e else ""
    if p and os.path.exists(p):
        df = pd.read_parquet(p, columns=["datetime", "volume"])
        v = np.zeros(N)
        t = pd.to_datetime(df.datetime)
        ii = ((t - pd.Timestamp(day + " 09:15:00")).dt.total_seconds()).to_numpy().astype(int)
        ok = (ii >= 0) & (ii < N)
        np.add.at(v, ii[ok], df.volume.to_numpy(float)[ok])
        return v, "hist1s"
    try:
        z = FL.load_day(day)
    except Exception:
        z = None
    if z is not None and "fvol" in z:
        fv = np.asarray(z["fvol"], float)
        if np.isfinite(fv).sum() > 1000:
            fv = pd.Series(fv).ffill().fillna(0.0).to_numpy()
            cm = np.maximum.accumulate(fv)
            v = np.diff(cm, prepend=cm[0])
            v[0] = 0.0
            return np.maximum(v, 0.0), "rec"
    return None, None


def vwap(ctx):
    """dict(vw, sd, rv, src): per-second VWAP, VWAP band sd (points), realised path scale (points), weight source."""
    day = ctx["day"]
    if day in _CACHE:
        return _CACHE[day]
    D = ctx["D"]
    p = FL._ffill0(np.asarray(D["fwd"], float))
    ok = np.isfinite(p)
    v, src = volume(day)
    if v is None:
        v = np.ones(N); src = "twap"
    w = np.where(ok, v, 0.0)
    pz = np.where(ok, p, 0.0)
    cw = np.cumsum(w)
    with np.errstate(all="ignore"):
        vw = np.cumsum(pz * w) / np.where(cw > 0, cw, np.nan)
        m2 = np.cumsum(pz * pz * w) / np.where(cw > 0, cw, np.nan)
        sd = np.sqrt(np.maximum(m2 - vw * vw, 0.0))
    fs = np.asarray(D["fs"], float)
    d60 = FL.lagdiff(fs, 60)
    d60 = np.where(np.isfinite(d60), d60, 0.0)
    # realised scale: per-second variance from 60-s changes so far, scaled to 1 hour
    k = np.maximum(np.arange(N) - 60, 1).astype(float)
    rvar = np.cumsum(d60 * d60) / 60.0 / k            # per-second variance (overlapping 60-s changes / 60)
    rv = np.sqrt(rvar * 3600.0)                       # one-hour realised move, points
    # rolling one-hour VWAP and its band (the anchor moves with the session)
    W = 3600
    def lagc(c):
        o = c.copy(); o[W:] = c[W:] - c[:-W]; return o
    cwr = lagc(cw); c1 = lagc(np.cumsum(pz * w)); c2 = lagc(np.cumsum(pz * pz * w))
    with np.errstate(all="ignore"):
        rvw = c1 / np.where(cwr > 0, cwr, np.nan)
        rsd = np.sqrt(np.maximum(c2 / np.where(cwr > 0, cwr, np.nan) - rvw * rvw, 0.0))
    out = dict(vw=vw, sd=sd, rv=rv, src=src, rvw=rvw, rsd=rsd)
    while len(_CACHE) >= 4:
        _CACHE.pop(next(iter(_CACHE)))
    _CACHE[day] = out
    return out


def edges(mask_up, mask_dn, gap, tag="", t0=0, t1=N):
    """first row of each stretch of a condition, at most one signal per gap s per side, rows t0..t1."""
    out = []
    for side, m in (("CE", mask_up), ("PE", mask_dn)):
        m = np.asarray(m, bool).copy()
        m[:t0] = False; m[t1:] = False
        w = np.flatnonzero(m & ~np.r_[False, m[:-1]])
        last = -10 ** 9
        for i in w:
            if i - last >= gap:
                out.append((int(i), side, tag)); last = i
    return sorted(out)
