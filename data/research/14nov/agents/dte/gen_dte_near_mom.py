"""near-expiry momentum (agent dte, 14 Nov): on expiry day and the two sessions before it (dte 0, 1, 2), buy the
DIRECTION of a 30-minute move of 0.45 day-sigmas (read at each minute's last second, one per side per 30 minutes,
09:35-14:45). Exit: hold up to 60 minutes, 30 % premium stop, no forward trail, no floor (expiry day keeps the base
premium trail)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\dte")
from dtelib import sig_dte

EXITS = dict(sl=0.30, trail=999.0, hold=3600, floor=None)


def signals(ctx):
    return sig_dte(ctx, {0, 1, 2}, "mom", L=30, z=0.45, m0=20, m1=330, exits=EXITS, tag=f"dmom{ctx['D']['dte']}")
