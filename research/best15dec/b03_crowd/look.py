import os, sys
sys.path.insert(0, r"D:\ApexOptions\research\best15dec")
import akit as AK
A = AK.alpha()
d = AK.K.DAYS[5]
print(len(AK.K.DAYS), d)
print(A["by"][d][:2])
D = AK.BK.C.load()[d]["books"]
print(len(D), sorted(D)[:200])
b = "ts_c20_9y"; print(D[b][:2])
print(A["sc"]["ledger"][:2])
import collections
c = collections.Counter(AK.fam(b) for b in D); print(c)
seen = []
def rec(day, trig, m, t, closed, ctx):
    seen.append((day, trig, m, t.get("t_in"), t.get("signal_trig")))
    return None
AK.run(extra=rec, days=[d])
for s in seen[:8]: print(s)
