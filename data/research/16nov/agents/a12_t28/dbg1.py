"""dbg1: why do the delta-0.46 books show no effect on normal days as yielding guests?"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a12_t28")
from common import lab
import ysim
import pandas as pd

base = lab.account()
res, info = ysim.run(["t28_core"], base=base)
r = pd.DataFrame(info["rows"])
d = "2026-10-26"
print(r[r.day == d].to_string())
print([(t["src"], t["time_in"], round(t["ret_pct"], 1)) for t in res[d]["trades"]])
print(res[d]["counts"])
print([x for x in res[d]["log"]][:12])
