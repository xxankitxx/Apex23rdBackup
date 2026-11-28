import sys, time; sys.path.insert(0, r'D:\ApexOptions\data\research\14nov\agents\expiry')
import xlab
t=time.time()
T, F = xlab.table(["2026-09-22"], every=1)
print(len(T), round(time.time()-t,1))
print(T.groupby(["ex","side"]).ret.agg(["count","mean"]))
print(F.iloc[[10, 200]].T.to_string())
