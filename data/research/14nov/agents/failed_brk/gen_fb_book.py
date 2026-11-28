"""FINALIST 1 (failed_brk): the failed-break book.
normal days: the prior session's high (low) is poked from below (above) after >= 10 min on the inside, and the
             forward comes back 6 pts inside within 30 min with the poke under half a day-sigma -> buy against the
             poke (PE after a failed high, CE after a failed low); reversion exit: premium target = 60 % of the
             level-to-30-min-extreme depth (less the 6 pts) by delta-gamma, stop -25 %, 45-min clock, no trail/floor.
expiry days: the same stop-hunt with 2 pts back inside, and the SLOW failure of the 15-minute opening range (outside
             >= 7 min, then 6 pts back inside within 30 min); the champion's expiry ladder.
Every input is known at the decision second (fb_lib, rows <= k)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fb_books as B
signals = B.union(B.PDX_N, B.PDX_X, B.OR15_X)
