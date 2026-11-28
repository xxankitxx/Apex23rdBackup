"""s05: every v1 and v2 class against random-minute controls on the same sessions (ctl.py)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a15_new_trend")
import runlib as R
import ctl
import ideas, ideas2

res = dict(R.load("out_s02_v1.pkl"), **R.load("out_s04_v2.pkl"))
C = {c.NAME: c for c in ideas.V1 + ideas2.V2}
for name, by_day in res.items():
    c = C[name]
    ctl.show(name, by_day, c.T0, c.T1, c.T1X)
