"""REFERENCE (exits_fade): the three fades, unchanged entries, with the champion's own ladders (arena defaults:
fastlab.NORM on normal days, fastlab.EXP on expiry days). The A/B baseline the reversion ladders are judged against."""
import sys, os
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xf import streams


def signals(ctx):
    return [(i, side, tag) for (i, side, tag, z) in streams(ctx["D"])["all"]]
