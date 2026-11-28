"""exits_trend finalist F1: the 20-minute breakout (new 1200-s extreme of the smoothed forward with 40 points behind it,
fam.sig_brk, one per side per 15 min) on NORMAL days from 10:15, held for a fixed 5 minutes: no trail, no floor, only a
wide -30 % premium stop. Tuned on the found split only (grid.py / grid2.py)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import fam

EXIT = dict(hold=300, sl=0.30, trail=999.0, floor=None, ptrail=False)


def signals(ctx):
    D, X = ctx["D"], ctx["X"]
    if D["dte0"]:
        return []
    return [(i, s, "brk_pm300w", dict(EXIT)) for (i, s, t) in fam.sig_brk(D, X, W=1200, vmin=40.0, gap=900) if i >= 3600]
