"""REVERSAL GAP + DIPS: gen_revgap's 09:20 entry, then, on the same reversal-gap days, buy back the gap's direction
after every 20-minute move AGAINST the gap of 0.4 day-sigmas (read at each minute's close, at least 20 minutes
apart), until 14:45. Normal days only, the champion's normal-day ladder."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from _genbase import bars
from gen_revgap import Z, LMAX, K, ploc
W, ZD, KEND = 20, 0.4, 330


def signals(ctx):
    if ctx["D"]["dte0"]:
        return []
    B = bars(ctx)
    if B is None or abs(B["g"]) < Z or ploc(B) > LMAX:
        return []
    s = 1.0 if B["g"] > 0 else -1.0; side = "CE" if s > 0 else "PE"
    out = [(60 * K + 59, side, "revgap")]
    c, em = B["c"], B["em"]; last = -999
    for k in range(W, KEND + 1):
        if -s * (c[k] - c[k - W]) >= ZD * em and k - last >= W:
            out.append((60 * k + 59, side, "dip")); last = k
    return out
