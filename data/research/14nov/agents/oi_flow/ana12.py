"""opening writer flow as the day's direction (found only, sim, default ladders): one trade at 09:45 or 10:15 in the
direction of (or against) the first 30 / 60 minutes' net writer flow; sign only, no threshold."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
from ana2 import T, test
for mm, f in ((30, "nf30"), (60, "nf60"), (30, "dpcr_d"), (60, "dpcr_d")):
    at = T.minute == mm
    test(f"open follow {f}@{mm}", at & (T[f] > 0), at & (T[f] < 0))
    test(f"open contra {f}@{mm}", at & (T[f] < 0), at & (T[f] > 0))
