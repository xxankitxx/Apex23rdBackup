"""dte switch, lower bar (agent dte, 14 Nov): as gen_dte_switch.py (near expiry dte 0-2 follow, far dte 3-4 fade a
30-minute move) with the bar at 0.35 day-sigmas instead of 0.45, for more trades. Exit: hold up to 60 minutes, 30 %
premium stop, no forward trail, no floor."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\dte")
from dtelib import sig_dte

NEAR, FAR = {0, 1, 2}, {3, 4}
EXITS = dict(sl=0.30, trail=999.0, hold=3600, floor=None)


def signals(ctx):
    dte = ctx["D"]["dte"]
    if dte not in NEAR | FAR:
        return []
    mode = "mom" if dte in NEAR else "fade"
    return sig_dte(ctx, NEAR | FAR, mode, L=30, z=0.35, m0=20, m1=330, exits=EXITS, tag=f"d{mode}{dte}")
