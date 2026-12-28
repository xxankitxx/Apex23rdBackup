import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np,pandas as pd
W='D:/ApexOptions/research/loss30/agents/06_work/'; X=pd.read_pickle(W+'X.pkl'); rng=np.random.default_rng(1); RU=[]; bad={'2026-11-13','2026-11-25','2026-12-01','2026-12-03','2026-12-10','2026-12-24'}
for per,ds in (('last30',L.L30),('early16',L.E16)):
  for b,g in X[X.period==per].groupby('book'):
    m=(((g.kind=='fill')&(g.vs_avg10>9))|((g.kind=='ret')&(g.vs_avg10>20))).values; ix=g.day.map({d:i for i,d in enumerate(ds)}).values; lg=np.log1p(g.cost.values/100)
    D=lambda q:100*np.expm1(np.bincount(ix,np.where(q,lg,0),len(ds))); a,n=D(np.ones(len(g),bool)),D(~m); z=n-a; r=[]
    for _ in range(1000):
        # same number dropped at random, within the same kind of trade
        q=np.ones(len(g),bool)
        for k in ('fill','ret'):
            p=np.where((g.kind==k).values)[0]; c=int((m&(g.kind==k).values).sum()); q[rng.choice(p,c,replace=False)]=False
        r.append((D(q)-a).mean())
    v=z[rng.integers(0,len(z),(3000,len(z)))].mean(1); ok=np.array([d not in bad for d in ds]); cd=np.bincount(ix,m,len(ds))
    print(per,b,'refused',m.sum(),'days',(cd>0).sum(),'gain %.2f (%.2f to %.2f)'%(z.mean(),*np.percentile(v,[5,95])),'beats random same kind %.0f%%'%(100*(np.array(r)<z.mean()).mean()),'without fault days %.2f'%z[ok].mean(),'new day avg %.2f'%n.mean(),'losing days %d>%d'%((a<0).sum(),(n<0).sum()))
    RU.extend(dict(idea='1_stretch_both_hindsight',setting='fill>9% + ret>20%',book=b,day=d,old_day_pct=round(x,3),new_day_pct=round(y,3),changed_trades=int(c)) for d,x,y,c in zip(ds,a,n,cd))
T=X[X.period=='last30']; F=L.facts(); F=F[F.period=='last30'].drop_duplicates('trade'); d=T.drop_duplicates('trade')
for n,g in (('ret lost',d[(d.kind=='ret')&(d.cost<=0)]),('all books expiry lost',F[(F.dte==0)&(F.cost<=0)]),('fill lost',d[(d.kind=='fill')&(d.cost<=0)]),('all books other days lost',F[(F.dte>0)&(F.cost<=0)])): print(n,len(g),'rose 10 pct after sale:',round(100*(g.after10>=10).mean()))
print('distinct',len(d),'lost',(d.cost<=0).sum(),d[d.cost<=0].how.value_counts().to_dict()); print(d.groupby('kind').slip_pct.describe(percentiles=[.5,.9]).round(2))
R=pd.concat([pd.read_csv(W+'rules.csv'),pd.read_csv(W+'rules5.csv'),pd.DataFrame(RU)]).drop_duplicates(['idea','setting','book','day']); R.to_csv(W+'rules.csv',index=False); print(len(R),R.groupby('idea').setting.nunique().to_dict())
