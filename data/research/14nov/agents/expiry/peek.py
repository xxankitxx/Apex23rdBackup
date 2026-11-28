import sys, time; sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\work')
import arena, numpy as np
t=time.time()
c = arena.context("2026-09-22")
print("load", round(time.time()-t,1))
D, X, M = c["D"], c["X"], c["M"]
print(sorted(D.keys()))
print(sorted(X.keys()))
print(c["meta"])
print(None if M is None else M.shape)
if M is not None:
    print(list(M.columns))
    print(M.iloc[[0,100,300]].T.to_string())
print(D["iv"], D["dte"], D["dte0"], D["expiry"], D["T"][[0, 10000, 19500]])
