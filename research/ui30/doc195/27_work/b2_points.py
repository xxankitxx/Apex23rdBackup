# agent 08 (and 09, 13): recorded rows, own arithmetic
import hdr; from hdr import *
import pickle, numpy as np
np.set_printoptions(suppress=True)
allh=[];ex=0;exn=0;mx=0;keys=set()
for dd in("23","24"):
    R=pickle.load(open(f"ev{dd}.pkl","rb"))
    held=[r for r in R if r[6] and not r[7]]
    p=[abs(r[9][3] or 0) for r in held if r[9][1]]; allh+=[(abs(r[9][3] or 0),15*(r[9][1] or 0)) for r in held]
    v=[r for r in held if r[10] is not None]
    f=[r[10] for r in v if r[10].get("fut") is not None]
    for x in f: keys|=set(x)
    und=sum(1 for x in f if x["watch_s"]<30); cand=sum(1 for x in f if x["room_status"]=="candidate")
    both=sum(1 for x in f if x["sup_level"] is not None and x["res_level"] is not None)
    print(dd,"rows",len(R),"held not halted",len(held),"with votes",len(v),"quality>0",len(p),"median abs",round(float(np.median(p)),4),">=1",sum(a>=1 for a in p),">=3",sum(a>=3 for a in p),"max",round(max(p),3))
    print("   fut",len(f),"watch<30",und,"max watch",max(x["watch_s"] for x in f),"candidate",cand,"none",sum(1 for x in f if x["room_status"] is None),"sup",sum(x["sup_level"] is not None for x in f),"res",sum(x["res_level"] is not None for x in f),"both",both,"b30",sum(x["balance_30s"] is not None for x in f),"b5m",sum(x["balance_5m"] is not None for x in f))
    fl=[r for r in R if not r[6] and not r[7]]; fv=[r[10] for r in fl if r[10] and r[10].get("fut") is not None]
    print("   flat usable",len(fl),"with votes",sum(r[10] is not None for r in fl),"fut",len(fv),"both",sum(x["sup_level"] is not None and x["res_level"] is not None for x in fv),"flat >=3",sum(abs(r[9][3] or 0)>=3 for r in fl),"max",max(abs(r[9][3] or 0) for r in fl))
    # formula from the document on the saved row itself
    for r in R:
        x=r[10]
        if not x or x.get("fut") is None or r[7]: continue
        if x.get("premiums_tested")!=0: continue
        side=1 if r[8][1]=="CE" else -1; pts=0;cov=0
        for a,s in(("sup",1),("res",-1)):
            if x[a+"_level"] is not None: pts+=side*s*15*.3*x[a+"_depth"]*x[a+"_strength"]/100; cov+=15*.3*x[a+"_depth"]
        if cov==0: continue
        exn+=1; d=abs(pts-(r[9][3] or 0)); mx=max(mx,d); ex+=d<0.0045*1.0 
print("saved keys",sorted(keys))
print("rows with only futures levels scoring:",exn,"document's formula within rounding of depth:",ex,"largest gap",round(mx,5))
a=np.array(allh); print("both days held",len(a),"p50/90/99/max points",np.percentile(a[:,0],[50,90,99,100]).round(2),"share >=1",round(100*(a[:,0]>=1).mean(),2),"cover p50/max",np.percentile(a[:,1],[50,100]).round(2))
