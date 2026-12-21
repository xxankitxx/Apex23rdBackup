import sys, os, time
sys.path.insert(0, r"D:\ApexOptions\research\best15dec")
import akit as AK, numpy as np
t0=time.time()
A = AK.alpha(); print(AK.K.line("alpha", A["sc"])); print(time.time()-t0)
print(AK.K.DAYS)
led = A["sc"]["ledger"]; print(len(led), led[0])
print(A["by"][AK.K.DAYS[0]][0])
for d in [AK.K.DAYS[0], AK.K.DAYS[-1]] + AK.NEW:
    try:
        f = AK.tape(d); a=np.asarray(f["fmid"],float)
        print(d, list(f.keys()), len(a), f["t_open"], time.strftime("%H:%M:%S", time.gmtime(f["t_open"]+19800)), a[:3], a[-3:], np.isnan(a).sum())
    except Exception as e: print(d, "ERR", repr(e))
print(A["ref"][:3], len(A["ref"]))
print(AK.BK.EXPIRY)
