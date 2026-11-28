"""failed_brk: generator factory. make(params) -> signals(ctx) for arena (the strict machine: one c per family).

params: fams (tuple of fb_lib families), c (points back inside the level), ww (s from break to failure), pmax_em (the
poke may not exceed this many day-sigmas), age (s the level stood), tmin / tmax (decision minute), trend ('with' =
only when the 60-minute move already points the trade's way, 'against', None), pmin (minimum poke, pts),
ttf_max (s), days ('normal' | 'expiry' | 'both'), exn / exe (exit names E0..E3 on normal / expiry days)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import arena, fb_lib
from apex import fastlab as FL

BASE = dict(fams=("rw1200",), c=6.0, ww=900, pmax_em=0.5, age=120, tmin=0, tmax=345, trend=None, pmin=0.0, ttf_max=None,
            days="both", exn="E0", exe="E0", dmin=0.0)


def _opt_at(D, i, side, dt):
    K = arena.pick_strike(D, i, side, dt)
    if K is None:
        return None
    F, T, s, call = float(D["fwd"][i]), float(D["T"][i]), float(D["iv"]), side == "CE"
    p = float(FL.b76(F, K, T, s, call)); dl, gm, th = FL.greeks(F, K, T, s, call)
    return dict(K=K, p=p, d=abs(float(dl)), g=float(gm))


def exits(D, e, name):
    if name == "E0":
        return {}
    if name == "E1":
        return dict(hold=1800)
    if name == "E2":
        return dict(trail=float(np.clip(e["P"] + e["c"] + 4.0, 8.0, 40.0)))
    if name == "E3":
        if D["dte0"]:
            return dict(hold=2700)
        ex = dict(sl=0.25, hold=2700, trail=fb_lib.NO, floor=None)
        o = _opt_at(D, e["k"], e["side"], arena.NORM["dt"])
        if o:
            ex["tp"] = float(np.clip((o["d"] * max(0.6 * e["depth"] - e["c"], 8.0) + 0.5 * o["g"] * max(0.6 * e["depth"] - e["c"], 8.0) ** 2) / o["p"], 0.03, 3.0))
        return ex
    raise ValueError(name)


def make(params):
    p = dict(BASE, **params)

    def signals(ctx):
        D = ctx["D"]
        if p["days"] == "normal" and D["dte0"]:
            return []
        if p["days"] == "expiry" and not D["dte0"]:
            return []
        em = float(ctx["meta"]["em"] or np.nan)
        if not em == em:
            return []
        ev = fb_lib.raw_events(ctx, fams=p["fams"], cs=(p["c"],), ww=p["ww"], age_min=max(int(p["age"]), 1), pmax_em=p["pmax_em"])
        out = []
        for e in ev:
            if e["P"] > p["pmax_em"] * em or e["P"] < p["pmin"]:
                continue
            if e["fam"] in ("rw1200", "rw3600", "day") and e["age"] < p["age"]:
                continue
            if p["ttf_max"] and e["ttf"] > p["ttf_max"]:
                continue
            if p.get("ttf_min") and e["ttf"] < p["ttf_min"]:
                continue
            if e["depth"] == e["depth"] and e["depth"] < p["dmin"]:
                continue
            if not (p["tmin"] <= e["minute"] < p["tmax"]):
                continue
            if p["trend"] == "with" and not (e["m3600"] > 0):
                continue
            if p["trend"] == "against" and not (e["m3600"] < 0):
                continue
            out.append((e["k"], e["side"], "fb_" + e["fam"], exits(D, e, p["exe"] if D["dte0"] else p["exn"])))
        out.sort(key=lambda s: s[0])
        return out
    return signals
