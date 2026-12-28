"""How far apart are the recorded and rebuilt day extremes and opening range, in % of the price, and do they jump after a restart? No outcomes."""
from rebuild import *
import collections
t0=time.time(); A=collections.defaultdict(list); perday=collections.defaultdict(lambda:collections.defaultdict(list)); first=collections.defaultdict(list)
for day in DAYS[int(sys.argv[1]):int(sys.argv[2])]:
    rs=rows(day)
    if not rs: continue
    d=Day(day); cache={}
    for key,t,book,row,px,sup,res in sorted(rs,key=lambda r:r[1]):
        if key not in d.ix: continue
        if key not in cache: i=d.ix[key]; cache[key]=Lev(d.a[i][:,0],d.age[i])
        L=cache[key]; sec=int(math.floor(t))-d.base
        if not L.ok: continue
        lvls,last=L.at(sec-1); m={n:v for v,n,_ in lvls if not n.startswith('swing')}
        for v,n in sup+res:
            if n in m: e=100*(v/m[n]-1); A[n].append(e); perday[day][n].append((sec,e))
for n,e in A.items(): e=np.array(e); print(n,len(e),'within .15%',round(np.mean(abs(e)<.15),2),'.5%',round(np.mean(abs(e)<.5),2),'2%',round(np.mean(abs(e)<2),2),'10%',round(np.mean(abs(e)<10),2),'quantiles',np.round(np.quantile(e,[.02,.1,.25,.5,.75,.9,.98]),2))
for day,x in perday.items():
    print(day,{n:round(float(np.mean([abs(q)>2 for _,q in l])),2) for n,l in x.items()},'first second with a wrong one',min([s for l in x.values() for s,q in l if abs(q)>2],default=None))
print(f'{time.time()-t0:.0f}s')
