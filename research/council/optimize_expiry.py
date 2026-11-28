"""
Optimize Expiry Sessions (0-DTE):
Evaluate whether quantitative account defenses (Whipsaw pause, DD breaker)
can eliminate the loss on 2026-11-03 and reduce the 12 losses on 2026-11-09.
"""
import pandas as pd
from apex import fastlab as FL
from apex.engine.council import adv_expand as A

# Load the 5 expiry sessions
CACHE_EXP = []
for day in FL.days():
    D = FL.load_day(day)
    if not D.dte0:
        continue
    L = FL.live_day(D)
    CACHE_EXP.append((D, L))

print(f"Loaded {len(CACHE_EXP)} expiry sessions.")
