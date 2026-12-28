import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
B=L.B; X=pd.read_pickle('X.pkl'); X=X[(X.period=='last30')&X.book.isin(['p02_clock','p02_top1','p05_adaptive'])].drop_duplicates('trade'); dl=L.L30; rng=np.random.default_rng(4)
def own(D,k,i,H=300):
    a=D.ask[k,i]; b=np.where(D.bid[k,i+1:i+H+1]>0,D.bid[k,i+1:i+H+1],np.nan); r=(b/a-1)*100; h=np.nan_to_num((r>=5)|(r<=-5)); j=int(h.argmax()) if h.any() else H-1; f=D.bid[k,i+2+j]; f=f if f>0 else b[j]; return (f/a-1)*100-.3
def sh(n,q,c):
    v=q.groupby('day')[c].agg(['sum','size']); o=v.values; i=rng.integers(0,len(o),(4000,len(o))); k=o[i].sum(1); k=k[:,0]/k[:,1]; o_=q.day.isin(dl[::2]); b=v['sum'].idxmax()
    print(n,c,'n',len(q),'days',len(v),'losing days',int((v['sum']<=0).sum()),'lost',int((q[c]<=0).sum()),'avg %+.2f (%+.2f %+.2f) odd %+.2f even %+.2f nobest %+.2f'%(q[c].mean(),*np.percentile(k,[5,95]),q[o_][c].mean(),q[~o_][c].mean(),q[q.day!=b][c].mean()))
for n in (4,5,6,7,8):
    q=X[X.burst>=n].copy()
    for lag in (0,1,2,3): q[f'lag{lag}']=[own(B.day(d),B.day(d).ix[k],i+lag) for d,k,i in zip(q.day,q.key,q.i)]
    sh(n,q,'cost')
    for lag in (0,1,2,3): sh(n,q,f'lag{lag}')
q=X[X.burst>=6].sort_values(['day','i']); keep=[]; last=('',-1)
for r in q.itertuples():
    ok=r.day!=last[0] or r.i>=last[1]; keep.append(ok); last=(r.day,r.j) if ok else last
q=q[keep]; sh('one position',q,'cost'); g=q.groupby('day').cost.apply(lambda v:((1+v/100).prod()-1)*100).reindex(dl).fillna(0); print('account avg day',round(g.mean(),2),'mid',g.median(),'worst',g.min().round(1),'without best 3',round(np.sort(g)[:-3].mean(),2)); print('call/put',q.groupby('rr').cost.agg(['size','mean']).round(2).to_dict('index'),'expiry',q.groupby(q.dte==0).cost.agg(['size','mean']).round(2).to_dict('index'))
old=X[X.burst<6]; print('trades refused',len(old),'lost',(old.cost<=0).sum(),'won',(old.cost>0).sum(),'avg',old.cost.mean().round(2))
