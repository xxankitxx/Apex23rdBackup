"""levels finalist 1, the levels book (tuned on FOUND only, 7 May - 16 Oct 2026).
normal days:  (a) break-and-hold FADE: 10:00-12:15, the forward approaches a level (prior-day high / low / close,
              five-day high / low, the day open, a round hundred) from >= 30 points away, pokes >= 12 points through
              it and stays beyond it for 300 s -> buy the option AGAINST the break; hold at most 30 minutes.
              (b) stretch from the open: the first time today the forward is >= 0.5 day-sigmas from the day open
              -> buy against it; hold at most 45 minutes.
expiry days:  break-and-hold FOLLOW at the same levels (same event, bought WITH the break), the champion's expiry ladder.
Every other exit is the champion's ladder. Causal (lv_gen; checked in p04_causal.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lv_gen
from lv_batches import F1, ANC, HWX
_g = lv_gen.make(dict(parts=[F1, dict(ANC, exits=dict(hold=2700)), HWX]))


def signals(ctx):
    return _g(ctx)
