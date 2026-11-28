"""REVERSAL GAP (gap theme, 14 Nov 2026).
The prior day closed in the far part of its range relative to today's gap (gap up after closing near the low, gap
down after closing near the high): overnight news has reversed the prior day's late move. Buy the gap's direction at
09:20 (the close of minute 5), normal days only, the champion's normal-day ladder.
Thesis found on 1-minute futures 2022-11..2024-11 (not in any arena split) and confirmed on found.
Parameters fixed before the option test: gap >= 0.2 day-sigmas (spot-corrected: today's open minus the prior close,
each net of its own day's futures basis), prior close in the far 40 % of the prior range, entry minute 5."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from _genbase import bars
Z, LMAX, K = 0.2, 0.4, 5


def ploc(B):
    rng = B["ph"] - B["pl"]
    loc = (B["pc"] - B["pl"]) / rng if rng > 0 else 0.5
    return loc if B["g"] > 0 else 1.0 - loc


def signals(ctx):
    if ctx["D"]["dte0"]:
        return []
    B = bars(ctx)
    if B is None or abs(B["g"]) < Z or ploc(B) > LMAX:
        return []
    return [(60 * K + 59, "CE" if B["g"] > 0 else "PE", "revgap")]
