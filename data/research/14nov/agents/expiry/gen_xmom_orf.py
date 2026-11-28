"""expiry agent - EXPIRY-DAY GAMMA MOMENTUM + OPENING-RANGE FIRST-TOUCH FADE (factory), expiry days only.

Two legs in one book (one position at a time; the harness keeps the order):
  1. momentum (gen_mom): the first minute an L-minute move reaches thr one-sigma day moves while the last 15
     minutes' realised volatility is at least the model's implied (rv >= rvmin): buy WITH the move.
  2. opening-range fade: the 15-minute opening range (09:15:00-09:29:59) is known from 09:30; the FIRST minute
     the index closes above its high -> buy a put, the first minute below its low -> buy a call (once a side a day).
     The first poke out of the opening range tends to fail (the one fade family that held over four years on
     normal days; on expiry days it is the morning complement of the momentum leg).
Decisions at each minute's last second i = 60m + 59, rows <= i only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\expiry")
import numpy as np
from gen_mom import make as make_mom, W_EXIT


def make(scales=((10, 0.3),), rvmin=1.0, mom_exit=None, orf_exit=None, orf_until=324, tag="xmo"):
    mom = make_mom(scales, rvmin, exits=mom_exit, tag=tag + "_mom")
    oex = dict(W_EXIT if orf_exit is None else orf_exit)

    def signals(ctx):
        D = ctx["D"]
        if not D["dte0"]:
            return []
        out = list(mom(ctx))
        fs = D["fs"]
        orh, orl = np.nanmax(fs[:900]), np.nanmin(fs[:900])
        done = {"CE": False, "PE": False}
        for m in range(15, min(orf_until, 324) + 1):
            i = 60 * m + 59
            f = fs[i]
            if f != f:
                continue
            if not done["PE"] and f > orh:
                out.append((i, "PE", tag + "_orf", oex)); done["PE"] = True
            if not done["CE"] and f < orl:
                out.append((i, "CE", tag + "_orf", oex)); done["CE"] = True
            if done["PE"] and done["CE"]:
                break
        return sorted(out, key=lambda s: s[0])
    return signals


signals = make()
