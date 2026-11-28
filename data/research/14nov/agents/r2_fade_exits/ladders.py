"""r2_fade_exits: the entry streams (the surviving round-1 fades, unchanged) and the exit ladders tried on them.
A ladder is f(ctx, i, side, own) -> exits dict for arena.run_day; `own` is the stream's own exits (xfade has one)."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
AG = os.path.dirname(HERE)
for _p in (r"D:\ApexOptions", r"D:\ApexOptions\data\research\14nov\work", HERE, os.path.join(AG, "exits_fade")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np
import arena
import r2fx
from r2fx import NO, carry_hold

_G = {}


def _gen(rel):
    if rel not in _G:
        _G[rel] = arena.load_gen(os.path.join(AG, rel))
    return _G[rel]


def _norm4(sig, tag=None):
    out = []
    for s in sig:
        ex = dict(s[3]) if len(s) > 3 and s[3] else {}
        out.append((int(s[0]), s[1], tag or s[2], ex))
    return out


def streams(ctx):
    """name -> [(i, side, tag, own_exits)] for this session (rows <= i only, as each generator guarantees)."""
    import xf
    D = ctx["D"]
    S = {}
    exp = bool(D["dte0"])
    S["hm"] = _norm4(_gen("regime/gen_hmm_fadecalm.py")(ctx))
    x3 = xf.streams(D)
    for k in ("f20", "f60", "orb"):
        S[k if k != "orb" else "o15"] = [(i, s, t, {}) for (i, s, t, z) in x3[k]]
    S["f3"] = [(i, s, t, {}) for (i, s, t, z) in x3["all"]]
    if not exp:
        S["ol"] = _norm4(_gen("opening/gen_orb_late.py")(ctx))
        S["xf"] = _norm4(_gen("squeeze/gen_xfade.py")(ctx))
        S["th"] = _norm4(_gen("heavyweights/gen_thrust.py")(ctx))
        S["u4"] = sorted(S["ol"] + S["xf"] + S["hm"] + S["th"], key=lambda s: s[0])
    return S


def random_entries(ctx, n=6):
    """the null: n entries at random minute ends 09:35-14:45 (expiry 14:35), random side; seeded by the date."""
    D = ctx["D"]
    rs = np.random.RandomState(int(ctx["day"].replace("-", "")) % (2 ** 31))
    m1 = 320 if D["dte0"] else 330
    ms = np.sort(rs.choice(np.arange(20, m1), size=n, replace=False))
    sd = rs.randint(0, 2, size=n)
    return [(60 * int(m) + 59, "CE" if s else "PE", "rnd", {}) for m, s in zip(ms, sd)]


R45 = dict(sl=0.25, trail=NO, floor=None, hold=2700)


def C(**kw):
    return lambda ctx, i, side, own: dict(kw)


def ST(spec, **kw):
    return lambda ctx, i, side, own: dict(kw, stall=spec)


def CARRY(budget, spec=None, lo=300, hi=2700, **kw):
    def f(ctx, i, side, own):
        D = ctx["D"]
        ex = dict(kw, hold=carry_hold(int(D["dte"]), i // 60, budget, lo, hi))
        if spec:
            ex["stall"] = spec
        return ex
    return f


def LATE(h_late=1200, after_min=105, spec=None, **kw):
    def f(ctx, i, side, own):
        ex = dict(kw)
        if i // 60 >= after_min:
            ex["hold"] = min(ex.get("hold", 2700), h_late)
        if spec:
            ex["stall"] = spec
        return ex
    return f


MR12 = ("mr", 1200, 60)
NV = {
    "CH": C(),
    "OWN": lambda ctx, i, side, own: dict(own),
    "R45": C(**R45),
    "R30": C(**dict(R45, hold=1800)),
    "R60": C(**dict(R45, hold=3600)),
    "R45tp20": C(**dict(R45, tp=0.20)),
    "R45st": ST((900, 0.05, 0.05), **R45),
    "R45mr06": ST(("mr", 600, 60), **R45),
    "R45mr12": ST(MR12, **R45),
    "R45mr18": ST(("mr", 1800, 60), **R45),
    "R45mf12": ST(("mf", 1200, 1.0, 60), **R45),
    "R45mf12h": ST(("mf", 1200, 0.5, 60), **R45),
    "R45vw": ST(("vw", 60), **R45),
    "R45v300": ST(("vel", 300, 0.3, 0.0), **R45),
    "R45v600": ST(("vel", 600, 0.3, 0.0), **R45),
    "R45iv": ST(("iv", 1200, 0.003, 60), **R45),
    "R45mr12v300": ST(("cmb", MR12, ("vel", 300, 0.3, 0.0)), **R45),
    "C15": CARRY(1.5, **{k: v for k, v in R45.items() if k != "hold"}),
    "C30": CARRY(3.0, **{k: v for k, v in R45.items() if k != "hold"}),
    "C15mr12": CARRY(1.5, MR12, **{k: v for k, v in R45.items() if k != "hold"}),
    "L20": LATE(1200, 105, **R45),
    "L20mr12": LATE(1200, 105, MR12, **R45),
}
ER = dict(sl=0.25, trail=NO, floor=None, ptrail=False, hold=900)
EV = {
    "CH": C(),
    "EH45": C(hold=2700),
    "ER15": C(**ER),
    "ER30": C(**dict(ER, hold=1800)),
    "ER15mr06": ST(("mr", 600, 60), **ER),
    "ER15v300": ST(("vel", 300, 0.3, 0.0), **ER),
    "EC3": CARRY(3.0, lo=180, **{k: v for k, v in ER.items() if k != "hold"}),
    "EC6": CARRY(6.0, lo=180, **{k: v for k, v in ER.items() if k != "hold"}),
    "CHmr06": ST(("mr", 600, 60)),
    "CHv300": ST(("vel", 300, 0.3, 0.0)),
}


def apply(ctx, sig, lad):
    return [(i, s, t, lad(ctx, i, s, own)) for (i, s, t, own) in sig]
