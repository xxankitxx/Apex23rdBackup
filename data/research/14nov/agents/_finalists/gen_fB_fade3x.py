"""Finalist B: the three fades (20 min / 0.6 sigma, 60 min / 0.7 sigma, first break of the 15-minute opening range)
on EXPIRY days only, the champion's expiry ladder with a 45-minute clock (agents/exits_fade gen_fade3_rt60's expiry leg)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\exits_fade"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
from xf import streams


def signals(ctx):
    D = ctx["D"]
    if not D["dte0"]:
        return []
    return [(i, side, tag, dict(hold=2700)) for (i, side, tag, z) in streams(D)["all"]]
