import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,glob,numpy as np,pandas as pd
W='D:/ApexOptions/research/loss30/agents/12_work/'; rng=np.random.default_rng(6)
def bt(g):
    g=g.values; r=rng.integers(0,len(g),(2000,len(g))); q=g[r].sum(1); return '%.2f (%.2f,%.2f)'%((g[:,0].sum()/g[:,1].sum()-g[:,2].sum()/g[:,3].sum(),)+tuple(np.nanpercentile(q[:,0]/q[:,1]-q[:,2]/q[:,3],[5,95])))
def gp(U,m,c): return pd.DataFrame(dict(d=U.day,a=U[c].where(m),an=m*1.,b=U[c].where(~m),bn=(~m)*1.)).groupby('d').sum()
Y=pd.concat([pd.read_pickle(f) for f in glob.glob(W+'y*.pkl')]); print('two years',Y.day.nunique(),'days',len(Y)); Y['yr']=Y.day.str[:4]
for ex in(False,True):
    U=Y[Y.ex==ex]
    for cut in(8.141,U.v.quantile(.8),U.v.quantile(.95)):
        m=U.v>=cut
        for c in('x5','x30'): print('expiry' if ex else 'other',c,'over',round(cut,1),'n',int(m.sum()),'avg',round(U[c][m].mean(),2),'rest',round(U[c][~m].mean(),2),'gap',bt(gp(U,m,c)),{y:round(g[c][m[g.index] if False else g.v>=cut].mean()-g[c][g.v<cut].mean(),2) for y,g in U.groupby('yr')})
F=L.facts(); F=F[(F.dte>0)&(F.book!='random_entry')].drop_duplicates('trade'); 
for k,m in(('avg10',F.vs_avg10>=8.141),('spread',F.spread_pct>=.264)):
    for p in('last30','early16'):
        x=F[F.period==p].copy(); x['m']=m; g=x.groupby(['day','book']).cost; x['e']=x.cost-g.transform('mean'); print(k,p,'same day, same book gap',bt(gp(x,x.m,'e')))
        x['e']=x.cost-x.groupby('day').cost.transform('mean'); print(k,p,'same day gap',bt(gp(x,x.m,'e')), 'cost part: spread of marked',round(x.spread_pct[x.m].mean(),3),'rest',round(x.spread_pct[~x.m].mean(),3), 'price',round(x.ask[x.m].median(),1),round(x.ask[~x.m].median(),1))
