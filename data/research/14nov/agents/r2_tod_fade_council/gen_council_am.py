"""r2_tod_fade_council finalist F1 "council_am": the round-1 fade survivors in ONE account on a clock.
Normal days, priority order (first wins an exact-second tie), each stream on its own round-1 exit ladder:
  orbL 10:15-13:00 (late first break of the 30/60-min opening range, faded; default ladder)
  f3rt 09:45-13:00 (f20 / f60 / orb15 fades; 60 %-retrace reversion ladder)
  thr  09:45-13:00 (heavyweight breadth thrust, faded; default ladder; needs captured minute data)
  s10  09:45-13:00 (10-min move of 0.2 day-sigmas, faded; default ladder)
  xf   09:45-13:00 (day-extreme box-break fade; sl 10 %, trail 25, 20-min clock)
Expiry days: f3rt 09:45-13:00 (expiry ladder, 45-min clock), s10 09:45-13:00 (expiry ladder).
No entries 09:15-09:45 and none from 13:00 (round-1 clock findings). One position at a time (the harness), rows <= i.
Tuned on found only; see t1_found.py / t2_loo.py / t3_found.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import council

SPEC = {"normal": [("orbL", "10:15", "13:00"), ("f3rt", "09:45", "13:00"), ("thr", "09:45", "13:00"), ("s10", "09:45", "13:00"), ("xf", "09:45", "13:00")],
        "expiry": [("f3rt", "09:45", "13:00"), ("s10", "09:45", "13:00")]}
signals = council.make(SPEC, tag="am")
