"""oi_flow: CALL-WALL ABANDON + bullish net writer flow, expiry days. As gen_cwab (call-wall OI down >= 0.8 % of the
chain's OI over 15 min) AND near-the-money writers' net flow over the same 15 min is bullish (put OI added minus call
OI added, strikes within 150 points, > 0): the covering is directional, not the afternoon's general square-off.
HOLD: time stop in seconds (None = the expiry ladder's 900)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import oi_lib

X = 0.008
HOLD = None


def signals(ctx):
    D = ctx["D"]
    if not D["dte0"]:
        return []
    O = oi_lib.feats(ctx)
    if O is None:
        return []
    on = (O.dcw15.to_numpy() <= -X) & (O.nf15.to_numpy() > 0)
    ex = {"hold": HOLD} if HOLD else None
    return [(int(i), "CE", "cwab_nf", ex) if ex else (int(i), "CE", "cwab_nf") for i in O.i.to_numpy()[on]]
