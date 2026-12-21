import os, sys
os.environ["APEX_PORT"]="9012"
sys.path.insert(0, r"D:\ApexOptions\research\best15dec")
import akit as AK
A = AK.alpha()
d = AK.K.DAYS[0]
print(len(AK.K.DAYS), d)
for x in A["by"][d][:3]: print(x)
print(A["sc"]["ledger"][:2])
print(A["sc"]["all36"])
print(list(A["sc"].keys()))
print(AK.fam("ts_c20_9y"), AK.fam("spot_orb45"), AK.fam("apex_edge"), AK.fam("noise_brk"), AK.fam("spot_pb45"))
print(sorted(AK.BK.EXPIRY))
print({b: len(v) for b, v in AK._D[d]["books"].items()} if True else 0)
