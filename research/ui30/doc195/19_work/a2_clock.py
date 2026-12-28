"""Clock check: is the price in the break log the last price of the archive in the same second? (no outcome looked at)"""
from hdr import *
for d in ('2026-10-30','2026-11-09','2026-11-20','2026-12-08','2026-12-24'):
    D=Day(d); c=collections.Counter(); n=0; fr=[]
    for e in breaks(d):
        k=e['key']
        if k not in D.ix: continue
        i=int(e['t'])-D.base; q=D.ix[k]; n+=1; fr.append(e['t']%1)
        for o in (-2,-1,0,1,2): c[o]+=abs(D.ltp[q,i+o]-e['px'])<0.011
    print(d,n,{o:round(100*c[o]/n) for o in sorted(c)},'fraction of second',np.round(np.percentile(fr,[5,50,95]),2))
