"""exits_trend helpers: entry-time quantities an exit may scale with (all from rows <= i)."""
import sys
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work'); sys.path.insert(0, r'D:\ApexOptions')
import numpy as np
from apex import fastlab as FL
import arena

_RV = {}


def rv15(D, i, W=1800):
    """realised 15-minute move (points) from the squared 60-s changes of the smoothed forward over the last W s."""
    key = (D["day"], W)
    if key not in _RV:
        _RV.clear()
        fs = FL._ffill0(D["fs"]).astype(float)
        d = np.full(len(fs), np.nan); d[60:] = fs[60:] - fs[:-60]
        sq = np.nan_to_num(d * d); ok = np.isfinite(d).astype(float)
        cs, cn = np.r_[0.0, np.cumsum(sq)], np.r_[0.0, np.cumsum(ok)]
        k = np.arange(len(fs)); lo = np.maximum(0, k + 1 - W)
        n = cn[k + 1] - cn[lo]
        v = np.where(n >= 300, (cs[k + 1] - cs[lo]) / np.maximum(n, 1), np.nan)
        _RV[key] = np.sqrt(15.0 * v)
    return float(_RV[key][i])


def opt_at(D, i, side, dt):
    """the strike the harness will pick and its model premium, |delta|, gamma at the decision second."""
    K = arena.pick_strike(D, i, side, dt)
    if K is None:
        return None
    F, T, s, call = float(D["fwd"][i]), float(D["T"][i]), float(D["iv"]), side == "CE"
    p = float(FL.b76(F, K, T, s, call))
    dl, gm, th = FL.greeks(F, K, T, s, call)
    return dict(K=K, p=p, d=abs(float(dl)), g=float(gm), th=float(th))


def sl_of(o, Z, lo=0.04, hi=0.6):
    """premium stop equivalent to an adverse forward move of Z points (delta-gamma)."""
    return float(np.clip((o["d"] * Z - 0.5 * o["g"] * Z * Z) / o["p"], lo, hi))


def tp_of(o, Z, lo=0.03, hi=3.0):
    """premium target equivalent to a favourable forward move of Z points."""
    return float(np.clip((o["d"] * Z + 0.5 * o["g"] * Z * Z) / o["p"], lo, hi))


def attach(c, sig, f):
    """attach exit overrides f(ctx, i, side) -> dict to each (i, side, tag); NaN values dropped (harness default)."""
    out = []
    for s in sig:
        i, side, tag = s[0], s[1], s[2]
        ex = f(c, i, side) or {}
        out.append((i, side, tag, {k: v for k, v in ex.items() if not (isinstance(v, float) and v != v)}))
    return out
