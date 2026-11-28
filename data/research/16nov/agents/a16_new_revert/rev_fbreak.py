"""rev_fbreak: the one reversal entry of agent a16_new_revert that is worth a SHADOW book (it does NOT clear the
16 Nov bar for the live pool: too few trades on the discovery sessions; see REPORT.md).

Failed break of the DAY's high or low (normal days, entries 10:00 to 14:30, buy only, |delta| >= 0.52):

  yes/no 1  the day's high (low) of the 5-s smoothed forward had stood for at least 20 minutes
  yes/no 2  the forward then went above (below) it by at least 3 and at most 30 points
  yes/no 3  within 15 minutes of the break it is back inside the old high (low) by 3 points
            ->  buy a PUT after a failed high, a CALL after a failed low: the strike with |delta| >= 0.52 nearest 0.52,
                bid-ask spread at most 2 % of the mid
  exits     premium stop -13 %, premium target +20 %, time limit 40 minutes (the engine's forced flat at 15:20 above all)

Every rule reads rows <= i only. Standalone: it is not a c20 class and shares no state with one.
Use: copy rev_ideas.py next to it (or into apex/engine/council/) and register `Strategy` as a council book.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rev_ideas import FailedBreak  # noqa: E402


class Strategy(FailedBreak):
    NAME = "FBRK"
    MATURE, MINX, MAXX, BACK, NMAX = 20 * 60, 3.0, 30.0, 3.0, 15 * 60
    SL, TP, HOLD = 0.13, 0.20, 40 * 60
    XSTOP = None          # no structure stop: the premium stop is the stop
    ER_MAX = None
    COOL, MAX_TRADES = 300, 6


class StrategyLoose(Strategy):
    """the loosest form the older sessions still support (level stood 10 min, break up to 60 points, back within 30 min)"""
    MATURE, MAXX, NMAX = 10 * 60, 60.0, 30 * 60
