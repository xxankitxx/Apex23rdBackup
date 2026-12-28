"""Does my rebuild give the levels the engine recorded at the purchases? No outcomes. For the 7,828 spaced starts."""
from rebuild import *
import pickle,collections,csv
P=pickle.load(open(H+'priors.pkl','rb')); t0=time.time(); C=collections.Counter(); byday=collections.defaultdict(lambda:[0,0]); byk=collections.defaultdict(lambda:[0,0]); ex=[]
for day in DAYS:
    rs=rows(day)
    if not rs: continue
    d=Day(day); cache={}
    for key,t,book,row,px,sup,res in spaced(rs):
        if key not in d.ix: continue
        if key not in cache:
            i=d.ix[key]; rec=P.get((day,key),{}); cache[key]=Lev(d.a[i][:,0],d.age[i],{q:min(v) for q,v in rec.items()})
        L=cache[key]
        if not L.ok: continue
        sec=int(math.floor(t))-d.base; lvls,last=L.at(sec-1)
        for side,rec in (('S',sup),('R',res)):
            if not rec: continue
            mine=sorted({round(float(v),2) for v,_,_ in lvls if (v<px*.999 if side=='S' else v>px*1.001)},reverse=side=='S')
            C['sides']+=1; z=rec[0][0]; ok=bool(mine) and abs(mine[0]-z)<max(.0015*px,.051)
            C['nearest equal']+=ok; byday[day][0]+=1; byday[day][1]+=ok
            for v,n in rec:
                same=[x for x in lvls if x[1]==n]; hit=any(abs(x[0]-v)<max(.0015*px,.051) for x in same); byk[n][0]+=1; byk[n][1]+=hit
            if not ok and len(ex)<0: ex.append((day,key,sec,side,px,z,rec[0][1],mine[:3]))
print(dict(C)); print({k:(v[0],round(v[1]/v[0],3)) for k,v in byk.items()})
print({k:round(v[1]/v[0],2) for k,v in byday.items()}); print(f'{time.time()-t0:.0f}s')
