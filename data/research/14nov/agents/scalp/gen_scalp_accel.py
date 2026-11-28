"""scalp finalist 1 - ACCELERATION BURST (normal days only).
Calculus entry: the 5-minute move of the smoothed forward is at least 2.0 one-sigma 5-minute moves (sigma from the
day's em: em * sqrt(300 / 22500)) AND the last 60 s carry at least 40 % of it (a uniform move would carry 20 %): the
move is accelerating. Buy WITH it (CE up, PE down), first second of each such stretch, at most one per 180 s a side.
Exit: a pure 3-minute time stop (no take-profit, no stop, no floor, no trail), cool 30 s. Reads rows <= i only.
Tuned on the found split only (scalp p4 / p5)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import fams
from p4_grid_lib import X_, accel
EXIT = X_(dict(sl=0.99, tp=None, hold=180))


def signals(ctx):
    if ctx["D"]["dte0"] or not ctx["meta"].get("em"):
        return []
    return fams.with_exits(accel(ctx, {}, L=300, z=2.0, frac=0.4), EXIT)
