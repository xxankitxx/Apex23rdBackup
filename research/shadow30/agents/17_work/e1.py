from b1 import *
Ax=T[T.book=='apex_edge']; Ro=T[T.book=='spot_orb45']; rng=np.random.default_rng(5)
def pair(day,orb):
    a=[(D.sec(r.t_in),D.sec(r.t_out),0,float(r.cost)) for r in Ax[Ax.day==day].itertuples()] if (D:=B.day(day)) else []
    x=sorted(a+orb); free=-1; out=[]
    for i,o,k,c in x:
        if i<free: continue
        out.append((k,c)); free=o
    return out
def rep(nm,f):
    for p,ds in (('30',Q.L30),('16',Q.E16),('46',DAYS)):
        P={d:pair(d,f(d)) for d in ds}; t=[y for d in ds for y in P[d]]; c=np.array([y[1] for y in t]); g=np.array([(np.prod([1+y[1]/100 for y in P[d]])-1)*100 for d in ds]); q=[g[rng.integers(0,len(g),len(g))].mean() for _ in range(4000)]; dt_=[bool(P[d]) for d in ds]
        print(f"{nm:34}{p} trades {len(c)} lost {(c<=0).sum()} avg {c.mean():+.2f} | losing days {int(sum(x<=0 and k for x,k in zip(g,dt_)))} winning {int((g>0).sum())} none {len(ds)-sum(dt_)} avg day {g.mean():+.2f} ({np.percentile(q,5):+.1f} to {np.percentile(q,95):+.1f}) mid {np.median(g):+.1f} worst {g.min():+.1f} w/o best 3 days {(g.sum()-np.sort(g)[-3:].sum())/(len(g)-3):+.2f} orb trades {sum(y[0] for y in t)} orb avg {np.mean([y[1] for y in t if y[0]] or [np.nan]):+.2f}")
def mk(lag,skip3=False): 
    def f(d):
        if skip3 and d=='2026-12-03': return []
        return [(a[7]+lag,a[5],1,float(a[4])) for a in rebuild(d,lag=lag) if a[3]]
    return f
rec=lambda d:[(B.day(d).sec(r.t_in),B.day(d).sec(r.t_out),1,float(r.cost)) for r in Ro[Ro.day==d].itertuples()]
rep('Pullback alone',lambda d:[]); rep('pair as recorded',rec)
rep('right range, today exits, 1 s',mk(1)); rep('right range, 2 s',mk(2)); rep('right range 1 s, no 3 Dec trade',mk(1,True))
