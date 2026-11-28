"""ml_gbm generator core: a frozen gradient-boosted scorer (trained by final.py on found-half sessions only) scores a
call and a put at each minute's last second from inputs known then; when a side's predicted result clears the
threshold the generator offers it (both sides, best first, when both clear), and arena takes it if flat.

Modes:
  "frozen"  every session: the model fitted on ALL found-half normal sessions (the deliverable).
  "wf"      found-half sessions: the walk-forward model fitted on the found months BEFORE the session's month
            (so the found row is out of sample); sessions before the first test month get no trades.
Sessions without captured inputs (ctx["M"] is None) use the price-only scorer of the same config."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import feats_px, learn

_MOD = {}
SHORT = dict(sl=0.10, trail=25.0, hold=1200, floor="ramp")


def _load(name):
    if name not in _MOD:
        _MOD[name] = pickle.load(open(os.path.join(HERE, f"model_{name}.pkl"), "rb"))
    return _MOD[name]


def signals_for(ctx, name, mode="frozen"):
    B = _load(name)
    D = ctx["D"]
    if D["dte0"] and not B.get("expiry", False):
        return []
    F = feats_px.px_feats(ctx)
    use_all = B["fs"] == "all" and ctx["M"] is not None
    if use_all:
        M = ctx["M"]
        F = F.merge(M.drop(columns=[c for c in ("day", "minute") if c in M.columns]), on="i", how="left")
    F["expiry"] = int(bool(D["dte0"]))
    key = "all" if use_all else "px"
    if mode == "wf":
        mon = ctx["day"][:7]
        S = B["wf"][key].get(mon)
        if S is None:
            return []
    else:
        S = B["full"][key]
    sc = S.score(F)
    th = getattr(S, "th", B["th"])
    ex = SHORT if B["lad"] == "short" and not D["dte0"] else None
    out = []
    ce, pe = np.asarray(sc["CE"]), np.asarray(sc["PE"])
    for n, i in enumerate(F.i.to_numpy()):
        a, b = ce[n] - th, pe[n] - th
        if a <= 0 and b <= 0:
            continue
        for side, v in sorted((("CE", a), ("PE", b)), key=lambda x: -x[1]):
            if v > 0:
                out.append((int(i), side, f"gbm_{name}") + ((ex,) if ex else ()))
    return out
