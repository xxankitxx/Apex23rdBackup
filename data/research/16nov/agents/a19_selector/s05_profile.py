"""s05: where does the time of one walk-forward run go? (so the later scripts stay under three minutes)"""
import cProfile
import pstats
import sys
import time

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a19_selector")
import sel
from sel import lab

t0 = time.time(); B = lab.books_by_day(); print("load", round(time.time() - t0, 1))
t0 = time.time(); base = lab.account(); print("baseline", round(time.time() - t0, 1))
t0 = time.time(); sel.records(("exp", "tod")); sel.index(("exp", "tod")); print("records+index", round(time.time() - t0, 1))
pr = cProfile.Profile(); pr.enable()
t0 = time.time(); r = sel.run(sel.C20 + sel.REPS); print("primary run", round(time.time() - t0, 1))
pr.disable()
pstats.Stats(pr).sort_stats("cumulative").print_stats(18)
