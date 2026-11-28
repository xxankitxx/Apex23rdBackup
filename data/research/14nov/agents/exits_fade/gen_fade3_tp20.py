"""FINALIST 2 (exits_fade): the three fades, unchanged entries, with a fixed-target REVERSION exit ladder:
  normal days: target +20 % of premium, stop 25 %, 45-minute clock, no forward trail, no profit floor.
  expiry days: the champion's expiry ladder (fastlab.EXP) with the clock lengthened from 15 to 45 minutes."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xf import streams, NO

TP, SL, HOLD, EXP_HOLD = 0.20, 0.25, 2700, 2700


def signals(ctx):
    D = ctx["D"]
    return [(i, side, tag, dict(hold=EXP_HOLD) if D["dte0"] else dict(tp=TP, sl=SL, hold=HOLD, trail=NO, floor=None))
            for (i, side, tag, z) in streams(D)["all"]]
