"""Opening theme finalist: quiet-day extreme fade (normal days). From 10:15, the first minute-end at which the smoothed
forward closes beyond the session's high (low) so far: buy a put (call), if the session's range so far is at most
0.9 day-sigmas (em). The champion's normal-day exit ladder. See openlib.qxf. Rows <= i only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\opening")
import openlib


def signals(ctx):
    return openlib.qxf(ctx, k0=60, rcap=0.9)
