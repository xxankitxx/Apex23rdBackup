"""volnorm_mom signal family: momentum normalised by volatility, read at each minute's last second (60 m + 59).

  z_I(L) = mom_L / (em15 * sqrt(L / 900))      the L-second move in units of the implied L-second move
  z_R(L) = mom_L / (rv1800 * sqrt(L))          ... in units of the realised move (15-s changes, last 30 minutes)
Every input reads rows <= i (fastlab lagdiff / roll_ext / roll_sum are causal)."""
import sys
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
from apex import fastlab as FL
N = FL.N


def local_rv(fs, W=1800):
    d = FL.lagdiff(fs, 15)
    d2 = np.where(np.isfinite(d), d * d, 0.0); ok = np.isfinite(d).astype(float)
    s = FL.roll_sum(d2, W); n = FL.roll_sum(ok, W)
    with np.errstate(all="ignore"):
        return np.sqrt(s / np.maximum(n, 1) / 15.0)


def zser(ctx, L, norm="I"):
    D, X = ctx["D"], ctx["X"]
    m = X[f"mom{L}"]
    with np.errstate(all="ignore"):
        if norm == "I":
            return m / (X["em15"] * np.sqrt(L / 900.0))
        if norm == "R":
            if "_rv1800" not in ctx:
                ctx["_rv1800"] = local_rv(D["fs"], 1800)
            return m / (ctx["_rv1800"] * np.sqrt(L))
    raise ValueError(norm)


def minutes(m0, m1):
    return [60 * m + 59 for m in range(m0, m1)]


def sig_nm(ctx, L=900, z=1.5, norm="I", fade=False, m0=1, m1=345, agree=None, er=None, edge=True, gap=0, exits=None, tag="nm",
           zmax=None):
    """buy WITH (or against, fade=True) an L-second move of at least z normalised units, minutes m0..m1-1.
    agree: tuple of other horizons whose moves must share the sign. er: (W, min efficiency).
    edge: only the first minute of each stretch; else every minute the condition holds (the harness skips busy ones)."""
    D, X = ctx["D"], ctx["X"]
    Z = zser(ctx, L, norm)
    out = []; prev = 0; last = {"CE": -10 ** 9, "PE": -10 ** 9}
    for i in minutes(m0, m1):
        zi = Z[i]
        s = 0
        if zi == zi:
            if zi >= z and (zmax is None or zi < zmax):
                s = 1
            elif zi <= -z and (zmax is None or zi > -zmax):
                s = -1
        if s and agree:
            for L2 in agree:
                v = X[f"mom{L2}"][i]
                if not (v == v) or np.sign(v) != s:
                    s = 0; break
        if s and er is not None:
            e = X[f"er{er[0]}"][i]
            if not (e == e) or e < er[1]:
                s = 0
        if s and (not edge or s != prev):
            b = -s if fade else s
            side = "CE" if b > 0 else "PE"
            if i - last[side] >= gap:
                out.append((i, side, tag, exits) if exits else (i, side, tag)); last[side] = i
        prev = s
    return out
