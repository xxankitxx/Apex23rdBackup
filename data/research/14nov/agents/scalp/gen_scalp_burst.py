"""scalp finalist 2 - BURST UNION (normal days only): finalist 1's acceleration burst OR a 2-minute move of at least
3.0 one-sigma 2-minute moves; buy with the move, 3-minute pure time exit, cool 30 s. More trades (about 4 a day on
the found split). Reads rows <= i only. Tuned on the found split only (scalp p4 / p5)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import fams
from p4_grid_lib import X_, accel
EXIT = X_(dict(sl=0.99, tp=None, hold=180))


def signals(ctx):
    if ctx["D"]["dte0"] or not ctx["meta"].get("em"):
        return []
    k = {}
    return fams.with_exits(sorted(accel(ctx, k, L=300, z=2.0, frac=0.4) + fams.mom(ctx, k, 120, 3.0)), EXIT)
