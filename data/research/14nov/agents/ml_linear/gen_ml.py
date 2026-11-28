"""ml_linear generator: a FROZEN direction-mirrored linear model per time-of-day block (fitted on the found half only,
coefficients in the JSON next to this file, chosen via leave-one-month-out CV inside found).

At each minute's decision second i = 60*m + 59 the model scores the CE side on the causal features (feats.py) and
the PE side on their mirror; if the better score clears that block's frozen threshold, buy that side. Every input is
read from rows <= i. One position at a time and the cooldown are the harness's."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import feats as FT
import cv as C

MODEL = os.environ.get("ML_LINEAR_MODEL", os.path.join(HERE, "model_A.json"))
_M = {}


def _load(path):
    if path not in _M:
        _M[path] = json.load(open(path))
    return _M[path]


def score_rows(F, G, blk):
    """F: raw features (CE view), G: mirrored (PE view). Returns (pce, pse) for the rows."""
    feats = blk["feats"]
    out = []
    for V in (F, G):
        X = V[feats].to_numpy(float)
        Z = np.clip(np.nan_to_num((X - np.array(blk["mu"])) / np.array(blk["sd"])), -4, 4)
        s = blk["b0"] + Z @ np.array(blk["w"])
        if blk.get("kind") == "logit":
            s = 1 / (1 + np.exp(-np.clip(s, -30, 30)))
        out.append(s)
    return out


def signals(ctx, model=None):
    m = _load(model or MODEL)
    D = ctx["D"]
    typ = "expiry" if D["dte0"] else "normal"
    if typ not in m:
        return []
    if not ctx["meta"].get("em"):
        return []
    F = C.add_derived(FT.feats(ctx))
    G = C.add_derived(FT.mirror(FT.feats(ctx)))
    for c in C.DER:
        G[c] = -F[c]
    sig = []
    for bname, blk in m[typ].items():
        a, z = blk["minutes"]
        k = ((F.minute >= a) & (F.minute <= z)).to_numpy()
        if not k.any():
            continue
        pce, pse = score_rows(F[k], G[k], blk)
        I = F.i.to_numpy()[k]
        ex = blk.get("exits")
        for i, a1, b1 in zip(I, pce, pse):
            best = max(a1, b1)
            if best > blk["thr"]:
                side = "CE" if a1 >= b1 else "PE"
                sig.append((int(i), side, "ml_" + bname, ex) if ex else (int(i), side, "ml_" + bname))
    return sorted(sig, key=lambda s: s[0])
