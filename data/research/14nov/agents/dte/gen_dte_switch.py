"""dte switch (agent dte, 14 Nov): the market's behaviour after a stretched move depends on sessions to expiry.
Near expiry (dte 0, 1, 2) a 30-minute move of 0.45 day-sigmas CONTINUES: buy its direction. Far from expiry (dte 3, 4)
it REVERTS: buy against it. Read at each minute's last second, at most one signal per side per 30 minutes, from
09:35; last entry 14:45 (EXIT_M1). Exit: hold up to 60 minutes, 30 % premium stop, no forward trail, no floor (the
expiry-day premium trail of the base ladder stays). Data used: the smoothed forward rows <= i and the day-sigma em
from the 20-session realised volatility (known before the open)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\dte")
from dtelib import sig_dte

NEAR, FAR = {0, 1, 2}, {3, 4}
L, Z, M0, M1 = 30, 0.45, 20, 330
EXITS = dict(sl=0.30, trail=999.0, hold=3600, floor=None)


def signals(ctx):
    dte = ctx["D"]["dte"]
    if dte in NEAR:
        return sig_dte(ctx, NEAR, "mom", L=L, z=Z, m0=M0, m1=M1, exits=EXITS, tag=f"dmom{dte}")
    if dte in FAR:
        return sig_dte(ctx, FAR, "fade", L=L, z=Z, m0=M0, m1=M1, exits=EXITS, tag=f"dfade{dte}")
    return []
