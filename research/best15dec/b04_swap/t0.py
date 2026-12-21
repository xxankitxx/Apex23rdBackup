import sys, os, json
sys.path.insert(0, r"D:\ApexOptions\research\best15dec")
import akit as AK
A = AK.alpha()
by = A["by"]
d0 = AK.K.DAYS[0]
print(len(AK.K.DAYS), d0)
print(by[d0][0])
print(A["sc"]["ledger"][0])
print(A["ref"][:3], len(A["ref"]))
D = AK.BK.C.load()[d0]["books"]
print(len(D), list(D)[:200])
print(D["ts_c20_9y"][0])
f = AK.tape(d0); print({k:(type(v), (len(v) if hasattr(v,'__len__') else v)) for k,v in f.items()})
p = AK.path(d0, by[d0][0]); print(type(p), len(p), p[:5])
print(AK.BK.EXPIRY)
print(AK.BK.FE.get((d0, by[d0][0]["src"], round(float(by[d0][0]["t_in"])))))
