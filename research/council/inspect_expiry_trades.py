"""
Examine the exact trades on the 5 Expiry Sessions
"""
import json
import glob
import pandas as pd

# Let's search where expiry trades are recorded
files = glob.glob("data/paper/*2026-10-19*.json*") + glob.glob("data/paper/*2026-10-27*.json*") + \
        glob.glob("data/paper/*2026-11-03*.json*") + glob.glob("data/paper/*2026-11-09*.json*") + \
        glob.glob("data/paper/*2026-11-17*.json*")

print("Found files:", files)

# Also check fastlab days for dte0
from apex import fastlab as FL
for day in FL.days():
    D = FL.load_day(day)
    if D.dte0:
        print(f"FastLab dte0 session: {day}, T len: {len(D.T)}")
