"""FINALIST 1 (exits_fade): the three fades, unchanged entries (lab1s.sig_fade 20 min / 0.6 day-sigma, 60 min / 0.7,
the first break of the 15-minute opening range until minute 150), with a REVERSION exit ladder:
  normal days: target = 60 % retrace of the stretch (forward points: the 20/60-min move, or the opening-range width),
               turned into a premium fraction by delta-gamma at entry; stop 25 % of premium; 45-minute clock;
               no forward trail, no profit floor.
  expiry days: the champion's expiry ladder (fastlab.EXP) with the clock lengthened from 15 to 45 minutes.
Every input is known at the decision second (the stretch and the greeks at row i)."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xf import streams, opt_at, tp_of, NO
import arena

R_RETRACE, SL, HOLD, EXP_HOLD = 0.60, 0.25, 2700, 2700


def signals(ctx):
    D = ctx["D"]
    out = []
    for (i, side, tag, z) in streams(D)["all"]:
        if D["dte0"]:
            out.append((i, side, tag, dict(hold=EXP_HOLD)))
            continue
        ex = dict(sl=SL, hold=HOLD, trail=NO, floor=None)
        o = opt_at(D, i, side, arena.NORM["dt"])
        if o and z > 0:
            ex["tp"] = tp_of(o, R_RETRACE * z)
        out.append((i, side, tag, ex))
    return out
