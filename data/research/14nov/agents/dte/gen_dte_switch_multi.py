"""dte switch, multi-scale (agent dte, 14 Nov): the dte switch (near expiry dte 0-2 follow, far dte 3-4 fade) read on
three time-scales at once: a 20-minute move of 0.37, a 30-minute move of 0.45 or a 60-minute move of 0.64 day-sigmas
(0.45 x sqrt(L/30)). Each scale fires at most once per side per its own length; the account takes them one at a time.
Exit: hold up to 60 minutes, 30 % premium stop, no forward trail, no floor."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\dte")
from dtelib import sig_dte

NEAR, FAR = {0, 1, 2}, {3, 4}
EXITS = dict(sl=0.30, trail=999.0, hold=3600, floor=None)
SCALES = ((20, 0.37), (30, 0.45), (60, 0.64))


def signals(ctx):
    dte = ctx["D"]["dte"]
    if dte not in NEAR | FAR:
        return []
    mode = "mom" if dte in NEAR else "fade"
    out = []
    for L, z in SCALES:
        out += sig_dte(ctx, NEAR | FAR, mode, L=L, z=z, m0=20, m1=330, exits=EXITS, tag=f"d{mode}{dte}_{L}")
    return sorted(out, key=lambda s: s[0])
