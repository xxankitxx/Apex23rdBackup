"""Opening theme finalist 2: quiet-day extreme fade, at most the first three new session extremes on each side
(normal days). As gen_qxf.py plus nth_max=3. See openlib.qxf. Rows <= i only."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\agents\opening")
import openlib


def signals(ctx):
    return openlib.qxf(ctx, k0=60, rcap=0.9, nth_max=3)
