# the same share over the 46 archived days' index (the engine's own swing is saved each second in the evidence rows only on the two days): held rows, and flat rows
import hdr; from hdr import *
import pickle
for dd in("23","24"):
    E=pickle.load(open(f"ev{dd}.pkl","rb"));a=[];b=[];keys=set()
    for r in E:
        d=r[10]
        if not d: continue
        s=d.get("sigma") if "sigma" in d else d.get("sigma15")
        keys|=set(d)
        if s is None: continue
        (a if r[6] else b).append(s)
    f=lambda v:f"{sum(min(6,max(1.5,x/2))==2.5 for x in v)/max(1,len(v)):.1%} of {len(v)}"
    print(dd,"held rows",f(a),"| flat rows",f(b),"|",sorted(keys)[:40])
