"""r2_xfade_two_sided finalist: the round-1 day-extreme break fade (squeeze/gen_xfade.py, same entries and ladder:
sl 10 %, trail 25 forward points, hold 20 minutes), with the day-type gauge as a switch: on a TREND day so far
(er3600 >= 0.1423, the efficiency ratio of the last hour, AND the day's range so far >= 0.823 x em, the one-sigma day
move) the fade stands down - the found half showed following the break there loses too (-2.3 % a trade), so the switch
goes to cash, not to the follow. Thresholds = the 75th / 60th percentiles of the found half's break events.
Found: 369 trades, 4.1 a day, +1.07 % a trade, day_sum +420, t 2.22 (xfade alone +0.88, +405, t 1.99).
Normal days only. Rows <= i only."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import gen_lib

signals = gen_lib.make(A=np.inf, FOLLOW=False, ER=0.14229383404002302, RT=0.8229099329440631, FAD="XE")
