"""levels finalist 2, the level part alone (tuned on FOUND only).
normal days: break-and-hold FADE at prior-day high / low / close, five-day high / low, the day open and round hundreds,
             10:00-12:15, hold at most 30 minutes (as gen_lv_book part a).
expiry days: break-and-hold FOLLOW at round hundreds only (the strikes where option writers must re-hedge)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lv_gen
from lv_batches import F1, F2
_g = lv_gen.make(dict(parts=[F1, F2]))


def signals(ctx):
    return _g(ctx)
