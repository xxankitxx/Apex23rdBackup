"""r2_fade_exits FINALIST 1: the day-extreme break fade (squeeze/gen_xfade.py entries, unchanged; normal days only)
with a REVERSION exit built for it: stop 25 % of premium, no forward trail, no profit floor, 45-minute clock, and a
STATE exit = sell when the smoothed forward is back at its rolling 10-minute mean (the mean is recomputed causally
every second; the rule is armed only if the entry is stretched against it; minimum hold 60 s).
Every input is known at the decision second (r2fx.py). Expiry days: nothing."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genlib
signals = genlib.make(normal=[("xf", "R45mr06")], expiry=None)
