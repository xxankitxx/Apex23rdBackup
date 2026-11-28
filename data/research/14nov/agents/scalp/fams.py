"""scalp entry families: every rule reads fs rows <= i only. Returns [(i, side, tag)]."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import slib, lab1s
from apex import fastlab as FL


def F(ctx, cache):
    if "F" not in cache:
        D = ctx["D"]; em = ctx["meta"]["em"]
        cache["F"] = slib.feats(np.asarray(D["fs"], float), em)
        cache["em"] = em
    return cache["F"]


def mom(ctx, cache, L, z, gap=180, fade=False, t_from=300, t_to=None):
    X = F(ctx, cache)
    with np.errstate(invalid="ignore"):
        up, dn = X[f"z{L}"] >= z, X[f"z{L}"] <= -z
    out = []
    for i, sg in slib.edges(up, dn, gap):
        if i < t_from or (t_to and i > t_to):
            continue
        s = -sg if fade else sg
        out.append((i, "CE" if s > 0 else "PE", f"mv{L}"))
    return out


def dev(ctx, cache, tau, z, gap=180, fade=False):
    X = F(ctx, cache)
    k = f"ema{tau}"
    if k not in cache:
        cache[k] = FL.ema(np.asarray(ctx["D"]["fs"], float), tau)
    d = (ctx["D"]["fs"] - cache[k]) / slib.sig_of(cache["em"], tau)
    with np.errstate(invalid="ignore"):
        up, dn = d >= z, d <= -z
    out = []
    for i, sg in slib.edges(up, dn, gap):
        if i < 300:
            continue
        s = -sg if fade else sg
        out.append((i, "CE" if s > 0 else "PE", f"dev{tau}"))
    return out


def exh(ctx, cache, z, L=180, back=30, gap=180):
    """a strong L-s move whose last `back` s turned against it: buy the turn (a fade)."""
    X = F(ctx, cache)
    with np.errstate(invalid="ignore"):
        up = (X[f"z{L}"] >= z) & (X[f"m{back}"] < 0); dn = (X[f"z{L}"] <= -z) & (X[f"m{back}"] > 0)
    return [(i, "PE" if sg > 0 else "CE", "exh") for i, sg in slib.edges(up, dn, gap) if i >= 300]


def newx(ctx, cache, W, zmin=None, L=300, gap=300):
    X = F(ctx, cache); fs = ctx["D"]["fs"]
    with np.errstate(invalid="ignore"):
        up, dn = fs > X[f"hi{W}"], fs < X[f"lo{W}"]
        if zmin is not None:
            up &= X[f"z{L}"] >= zmin; dn &= X[f"z{L}"] <= -zmin
    return [(i, "CE" if sg > 0 else "PE", f"nx{W}") for i, sg in slib.edges(up, dn, gap) if i >= 300]


def fade4y(ctx, cache, Wmin=20, z=0.6):
    return lab1s.sig_fade(ctx["D"], Wmin, z)


def with_exits(sigs, ex):
    return [(i, s, t, ex) for i, s, t in sigs] if ex else sigs
