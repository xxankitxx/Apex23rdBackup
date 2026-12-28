"""Independent recount of the main table from the trade list (written by the main session, 23 Dec)."""
import csv,numpy as np,collections
T=[r for r in csv.DictReader(open("trades_hist2.csv"))]
print(collections.Counter((r['mode'],) for r in T))
rng=np.random.default_rng(7)
for mode in sorted({r['mode'] for r in T}):
    X=[r for r in T if r['mode']==mode]
    by=collections.defaultdict(list)
    for r in X: by[r['day']].append(float(r['net_ret']))
    s=np.array([sum(v) for v in by.values()]); n=np.array([len(v) for v in by.values()])
    i=rng.integers(0,len(s),(4000,len(s))); b=s[i].sum(1)/n[i].sum(1)
    cap=[np.prod([1+x/100 for x in v])-1 for v in by.values()]
    ov=sum(1 for d in by for a,c in zip([r for r in X if r['day']==d],[r for r in X if r['day']==d][1:]) if c['time_in']<a['time_out'])
    print(mode,"trades",n.sum(),"lost",sum(float(r['net_ret'])<0 for r in X),"mean %.2f"%(s.sum()/n.sum()),"range %.2f %.2f"%tuple(np.percentile(b,[2.5,97.5])),"losing days",sum(c<0 for c in cap),"of",len(cap),"overlaps",ov,"entry range",min(float(r['entry']) for r in X),max(float(r['entry']) for r in X))
    for bk in ('apex_edge','spot_orb45'):
        v=[float(r['net_ret']) for r in X if r['book']==bk]; print("   ",bk,len(v),"%.2f"%np.mean(v),collections.Counter(r['reason'].split(' ')[0] for r in X if r['book']==bk).most_common(5))
