"""Look at single cases where the recorded day/opening levels and the rebuilt ones differ over 2 %. No outcomes."""
from rebuild import *
import collections
for day in sys.argv[1:]:
    d=Day(day); cache={}; seen=set()
    for key,t,book,row,px,sup,res in sorted(rows(day),key=lambda r:r[1]):
        if key not in d.ix: continue
        if key not in cache: i=d.ix[key]; cache[key]=Lev(d.a[i][:,0],d.age[i])
        L=cache[key]; sec=int(math.floor(t))-d.base; lvls,last=L.at(sec-1); m={n:(v,s) for v,n,s in lvls if not n.startswith('swing')}
        for v,n in sup+res:
            if n in m and abs(v/m[n][0]-1)>.02 and (key,n,v) not in seen and len(seen)<14:
                seen.add((key,n,v)); s=int(m[n][1]) if 'day' in n else None
                a=d.a[d.ix[key]]; near=a[max(0,(s or 900)-2):(s or 900)+3,0] if s else a[899:905,0]
                # when did the price first/last trade at the recorded value
                l=a[:,0]; hit=np.flatnonzero(np.abs(l[900:sec]-v)<.026)+900
                print(day,key[10:],'at',sec,n,'recorded',v,'rebuilt',m[n][0],'set at',s,'prices there',np.round(near,2),'recorded value traded first/last at',(hit[0],hit[-1]) if len(hit) else None)
