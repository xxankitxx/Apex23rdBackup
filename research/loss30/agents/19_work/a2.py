from c import *
import glob
A=pd.concat([pd.read_pickle(f) for f in glob.glob(W+'a[012].pkl')]); A['l']=A.cost<=0
for u in(1,5,10): A[f'u{u}']=A.peak>=u; A[f'ul{u}']=A[f'u{u}']&A.l
rng=np.random.default_rng(1)
def rate(x,u): return 100*x[f'ul{u}'].sum()/max(1,x[f'u{u}'].sum())
for per in(['last30'],['early16']):
    print(per)
    for b,g in A[A.period.isin(per)].groupby('book'):
        for k in('real','rebuilt','random','random other side'):
            x=g[g.kind==k]; 
            if len(x)<20: continue
            print(f"{b:22s}{k:18s} n{len(x):6d} days{x.day.nunique():3d} avg {x.cost.mean():+.2f} lost {100*x.l.mean():.0f}% straight {100*(x.l&~x.u1).mean():.0f}% | up5: {100*x.u5.mean():.0f}% of trades, of those lost {rate(x,5):.0f}% | up10: {100*x.u10.mean():.0f}%, lost {rate(x,10):.0f}% | up1 lost {rate(x,1):.0f}%")
        ds=sorted(g.day.unique()); P={(k,c):g[g.kind==k].groupby('day')[c].sum().reindex(ds).fillna(0).values for k in('rebuilt','random') for c in('u5','ul5')}; d=[]
        for _ in range(2000):
            i=rng.integers(0,len(ds),len(ds)); a=P[('rebuilt','ul5')][i].sum()/max(1,P[('rebuilt','u5')][i].sum()); c=P[('random','ul5')][i].sum()/max(1,P[('random','u5')][i].sum()); d.append(100*(a-c))
        print(f"   book minus random, lost after 5 % up: {rate(g[g.kind=='rebuilt'],5)-rate(g[g.kind=='random'],5):+.0f} points, 90 % range {np.percentile(d,5):+.0f} to {np.percentile(d,95):+.0f}")
