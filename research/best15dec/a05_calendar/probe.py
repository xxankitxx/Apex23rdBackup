import sys, os, json
os.environ["APEX_PORT"] = "9005"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bkit as BK
import numpy as np
F = BK.CONDUCTORS["four"]
b0, _ = BK.run(F); b1, r1 = BK.run(F, BK.bg())
o0, s0 = BK.summary(b0, [], b0); o1, s1 = BK.summary(b1, r1, b0)
print({k: v for k, v in s1.items() if k not in ("day_by_day", "ledger")})
print(o0); print(o1)
print("EXPIRY", sorted(BK.EXPIRY)); print("DAYS", BK.K.DAYS)
t = b1[BK.K.DAYS[0]][0]; print(t)
k = next(iter(BK.FE)); print(k, BK.FE[k])
# dte per day
dd = {}
for (d, b, ti), f in BK.FE.items():
    dd.setdefault(d, set()).add(round(float(f["dte"]), 1))
for d in BK.K.DAYS: print(d, sorted(dd.get(d, [])), d in BK.EXPIRY)
print(s1["day_by_day"][0]); print(s1.get("ledger", [None])[0])
