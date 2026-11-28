"""exits_fade helpers: the three fade entries (unchanged) and entry-time quantities an exit may scale with.
Everything here reads rows <= i only."""
import sys
sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work'); sys.path.insert(0, r'D:\ApexOptions')
import numpy as np
from apex import fastlab as FL
import arena, lab1s

NO = 999.0          # "no trail": a forward trail no session reaches


def sig_orb(D, rng_min=15, until_min=150):
    """the first break of the 15-minute opening range, faded (as s39_fade_grid_1s.sig_orb), read at minute ends."""
    fs = D["fs"]; r = rng_min * 60
    seg = fs[:r]; seg = seg[np.isfinite(seg)]
    if not len(seg):
        return []
    hi, lo = seg.max(), seg.min()
    for i in range(r + 59 - (r % 60), until_min * 60, 60):
        f = fs[i]
        if f == f:
            if f > hi:
                return [(i, "PE", "orb", float(hi - lo))]
            if f < lo:
                return [(i, "CE", "orb", float(hi - lo))]
    return []


def fade(D, W, z, tag):
    """lab1s.sig_fade with the size of the stretch (forward points) carried along as a 4th field."""
    fs = D["fs"]; out = []
    for (i, side, _) in lab1s.sig_fade(D, W, z):
        out.append((i, side, tag, float(abs(fs[i] - fs[i - W * 60]))))
    return out


def streams(D):
    """name -> list of (i, side, tag, size); 'all' = the three together (one position at a time)."""
    a = fade(D, 20, 0.6, "f20"); b = fade(D, 60, 0.7, "f60"); c = sig_orb(D, 15, 150)
    return {"f20": a, "f60": b, "orb": c, "all": sorted(a + b + c, key=lambda s: (s[0], s[2]))}


def opt_at(D, i, side, dt):
    """the strike the harness will pick and its model premium, |delta|, gamma at the decision second."""
    K = arena.pick_strike(D, i, side, dt)
    if K is None:
        return None
    F, T, s, call = float(D["fwd"][i]), float(D["T"][i]), float(D["iv"]), side == "CE"
    p = float(FL.b76(F, K, T, s, call))
    dl, gm, th = FL.greeks(F, K, T, s, call)
    return dict(K=K, p=p, d=abs(float(dl)), g=float(gm), th=float(th))


def tp_of(o, Z, lo=0.03, hi=3.0):
    """premium target equivalent to a favourable forward move of Z points (delta-gamma)."""
    return float(np.clip((o["d"] * Z + 0.5 * o["g"] * Z * Z) / o["p"], lo, hi))


def sl_of(o, Z, lo=0.04, hi=0.6):
    """premium stop equivalent to an adverse forward move of Z points (delta-gamma)."""
    return float(np.clip((o["d"] * Z - 0.5 * o["g"] * Z * Z) / o["p"], lo, hi))


def em15(D, i):
    """the 15-minute one-sigma move (points) from the day's model IV (lab1s.feats_full em15)."""
    return float(D["fs"][i] * D["iv"] * np.sqrt(900.0 / FL.YEAR_S))
