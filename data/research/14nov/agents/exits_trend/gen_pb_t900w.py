"""exits_trend finalist F2: the champion's own normal-day entry (20-minute pullback, fam.sig_pb W=1200 vmin=40 pb=0.5
amax=900 rs=5) with a different exit: a fixed 15-minute hold, no trail, no profit floor, only a wide -30 % premium stop.
A REPLACEMENT for the champion's normal-day ladder (-15 % stop, 40-pt trail, ramp floors, 90-min clock), not an addition.
Expiry days: no trades (the champion's expiry leg is untouched). Tuned on the found split only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import fam

EXIT = dict(hold=900, sl=0.30, trail=999.0, floor=None, ptrail=False)


def signals(ctx):
    D, X = ctx["D"], ctx["X"]
    if D["dte0"]:
        return []
    return [(i, s, "pb_t900w", dict(EXIT)) for (i, s, t) in fam.sig_pb(D, X, W=1200, vmin=40.0, pb=0.5, amax=900, rs=5.0)]
