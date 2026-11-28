import numpy as np
import fams, slib


def X_(e):
    d = dict(floor=None, trail=9999.0, ptrail=False, cool=30); d.update(e); return d


def only(typ, f):
    return lambda c, k: (f(c, k) if (c["D"]["dte0"] == (typ == "expiry")) else [])


def rnd(side, hold, step=900):
    return lambda c, k: [(i, side, "rnd", X_(dict(sl=0.99, tp=None, hold=hold))) for i in range(600, 20400, step)]


def accel(c, k, L=300, z=2.0, frac=0.4, gap=180):
    """calculus burst: the L-s move is at least z sigmas AND the last 60 s carry at least frac of it (uniform = 60/L):
    the move is accelerating. Buy with it."""
    X = fams.F(c, k)
    with np.errstate(invalid="ignore"):
        up = (X[f"z{L}"] >= z) & (X["m60"] >= frac * X[f"m{L}"]); dn = (X[f"z{L}"] <= -z) & (X["m60"] <= frac * X[f"m{L}"])
    return [(i, "CE" if sg > 0 else "PE", "acc") for i, sg in slib.edges(up, dn, gap) if i >= 300]
