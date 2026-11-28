"""oi_flow: CALL-WALL ABANDON on expiry days (theme: buy toward the side the writers are abandoning).

On an expiry session, at each minute's last second: the call wall is the strike above the price with the most call
open interest (of the 13 captured strikes); if the OI at that strike has FALLEN by at least 0.8 % of the whole captured
chain's OI over the last 15 minutes (call writers covering their wall), buy a call (the arena's default expiry ladder,
dt 0.65, cool 60 s). Reads only bars that closed by the decision second. Normal days: no trades (the same rule loses on
normal days, and no OI input carried information beyond price there).
One parameter (0.8 %), chosen in the middle of the plateau 0.7 to 1.0 % on the found split."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np
import oi_lib

X = 0.008
COOL = None          # None = the ladder's own cooldown


def signals(ctx):
    D = ctx["D"]
    if not D["dte0"]:
        return []
    O = oi_lib.feats(ctx)
    if O is None:
        return []
    on = (O.dcw15.to_numpy() <= -X)
    ex = {"cool": COOL} if COOL else None
    return [(int(i), "CE", "cwab", ex) if ex else (int(i), "CE", "cwab") for i in O.i.to_numpy()[on]]
