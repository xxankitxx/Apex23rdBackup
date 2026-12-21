import os, sys
os.environ["APEX_PORT"]="9003"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bkit as BK, numpy as np
R=BK.R
d=BK.K.DAYS[0]; f=R.fl(d)
print(type(f), list(f.keys()) if isinstance(f,dict) else f)
for k,v in f.items():
    print(k, type(v), getattr(v,'shape',None), (v[:3] if hasattr(v,'__len__') else v))
by,ref=BK.run(BK.CONDUCTORS["four"],BK.bg())
print(by[d][0]); print({BK.fam(b) for b in ["ts_c20_9y","spot_orb45","apex_edge","noise_brk"]})
k=list(BK.FE.keys())[0]; print(k, BK.FE[k])
print(BK.K.DAYS)
