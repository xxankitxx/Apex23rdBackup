"""levels finalist 3, the option chain's open-interest walls as levels (tuned on FOUND only). Needs the captured
minute data (ctx["M"]); sessions without it trade nothing.
normal days: break-and-hold FADE through the call wall (biggest call OI above) or the put wall (biggest put OI below),
             10:00-12:15, hold at most 30 minutes.
expiry days: break-and-hold FOLLOW through the walls, the champion's expiry ladder."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lv_gen
from lv_batches import F1, HWX, WALLS
_g = lv_gen.make(dict(parts=[dict(F1, lv=WALLS), dict(HWX, lv=WALLS)]))


def signals(ctx):
    return _g(ctx)
