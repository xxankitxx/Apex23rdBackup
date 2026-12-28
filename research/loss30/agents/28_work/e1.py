from lib import *
import glob
O=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(W+'of*.pkl'))]); O=O[O.day<'2026-10-17']; Y=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(W+'y?.pkl'))]); Y=Y[Y.day<'2026-10-17']; print(O.columns.tolist(),O.who.value_counts().to_dict()); print(Y.columns.tolist())
H='2025-11-01'; days=sorted(Y.day.unique()); print('sessions',len(days))
rng=np.random.default_rng(1)
def bs(v): v=v.to_numpy(float); m=rng.choice(v,(3000,len(v))).mean(1); return tuple(np.percentile(m,[5,95]).round(2).tolist())
for ex in ('real','br','mid'):
    print('exit',ex)
    for w in ('fade','follow'):
        t=O[(O.who==w)&O[ex].notna()]; v=t[ex]; s=v.sort_values(); print(f"  {w:7} n {len(v)} lost {(v<=0).sum()} avg {v.mean():+.2f} {bs(v)} halves {v[t.day<H].mean():+.2f} {v[t.day>=H].mean():+.2f} odd/even {v[t.day.str[-1].astype(int)%2==1].mean():+.2f} {v[t.day.str[-1].astype(int)%2==0].mean():+.2f} without best 5 {s[:-5].mean():+.2f}")
    r=O[O.who.str.startswith('rnd')&O[ex].notna()]; f=O[(O.who=='fade')&O[ex].notna()]; k=r.groupby('who')[ex].mean(); print(f"  random  n {len(r)} avg {r[ex].mean():+.2f} each set {k.round(2).tolist()}")
f=O[O.who=='fade']; print('by quarter'); q=pd.PeriodIndex(f.day,freq='Q'); print(f.groupby(q)[['real','br','mid']].agg(['size','mean']).round(2).to_string())
# recorded trades
T=load(); r=T[T.book=='orbfade']; print('recorded',len(r),'lost',(r.cost<=0).sum(),'avg',r.cost.mean().round(2),bs(r.cost),'before 12 Nov',r.cost[r.day.isin(L.E16)].tolist()); print(r[['day','a','z_','rr','cost','cost1','costr','how']].round(2).to_string())
r=r[r.day.isin(L.L30)]; s=r.cost.sort_values(); print('30 days without best 1, 2:',s[:-1].mean().round(2),s[:-2].mean().round(2))
