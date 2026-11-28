"""auditor: plain baselines and the reference families, as generator functions (one file per generator wraps these)."""
import sys, zlib
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import fam, lab1s

T0, T1N, T1E = 60, 345 * 60, 325 * 60


def _rng(ctx, salt):
    return np.random.default_rng(zlib.crc32((ctx["day"] + salt).encode()))


def ce0930(ctx):
    return [(900, "CE", "ce0930")]


def pe0930(ctx):
    return [(900, "PE", "pe0930")]


def coin0930(ctx):
    return [(900, "CE" if _rng(ctx, "coin").random() < 0.5 else "PE", "coin0930")]


def rand4(ctx):
    """four random seconds a day, a random side each (only the ones that land while flat are taken)."""
    r = _rng(ctx, "rand4")
    t1 = T1E if ctx["D"]["dte0"] else T1N
    ii = np.sort(r.integers(T0, t1, 4))
    return [(int(i), "CE" if r.random() < 0.5 else "PE", "rand4") for i in ii]


def always(ctx):
    """a signal every minute with a random side: in the market almost all day (the cost of trading itself)."""
    r = _rng(ctx, "always")
    t1 = T1E if ctx["D"]["dte0"] else T1N
    return [(int(i), "CE" if r.random() < 0.5 else "PE", "always") for i in range(T0, t1 + 1, 60)]


def champion(ctx):
    D, X = ctx["D"], ctx["X"]
    if D["dte0"]:
        return lab1s.sig_exp(D, X)
    return fam.sig_pb(D, X, W=1200, vmin=40.0, pb=0.5, amax=900, rs=5.0)


def champ_rside(ctx):
    r = _rng(ctx, "rside")
    return [(s[0], "CE" if r.random() < 0.5 else "PE", "rside") for s in champion(ctx)]


def champ_flip(ctx):
    return [(s[0], "PE" if s[1] == "CE" else "CE", "flip") for s in champion(ctx)]


def fade20(ctx):
    return lab1s.sig_fade(ctx["D"], 20, 0.6)


def fade60(ctx):
    return lab1s.sig_fade(ctx["D"], 60, 0.7)


def orbfade(ctx):
    """the first break of the 15-minute opening range, faded (one a day)."""
    fs = ctx["D"]["fs"]
    hi, lo = np.nanmax(fs[:900]), np.nanmin(fs[:900])
    for i in range(900, 325 * 60):
        f = fs[i]
        if f > hi:
            return [(i, "PE", "orbfade")]
        if f < lo:
            return [(i, "CE", "orbfade")]
    return []


GENS = dict(ce0930=ce0930, pe0930=pe0930, coin0930=coin0930, rand4=rand4, always=always, champion=champion,
            champ_rside=champ_rside, champ_flip=champ_flip, fade20=fade20, fade60=fade60, orbfade=orbfade)
