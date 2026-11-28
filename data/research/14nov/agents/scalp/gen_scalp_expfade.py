"""scalp finalist 3 - EXPIRY EXHAUSTION BOUNCE (expiry days only).
Entry: the 3-minute move of the smoothed forward is at least 1.5 one-sigma 3-minute moves (em * sqrt(180 / 22500))
and the last 30 s went the other way: buy the turn (PE after an exhausted rise, CE after an exhausted fall), first
second of each stretch, at most one per 180 s a side. Exit: take-profit 6 %, stop 10 %, time 300 s, no floor/trail,
cool 30 s. Centre fixed in scalp p3 (found only). WARNING from p4 / p5 controls: on the found split its 2-minute
fixed-time result is negative (-0.30 % a trade); the profit lives in the take-profit / stop shape, and random entries
with the same shape also made money on found-split expiry days."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import fams
from p4_grid_lib import X_
EXIT = X_(dict(tp=0.06, sl=0.10, hold=300))


def signals(ctx):
    if not ctx["D"]["dte0"] or not ctx["meta"].get("em"):
        return []
    return fams.with_exits(fams.exh(ctx, {}, 1.5, L=180, back=30), EXIT)
