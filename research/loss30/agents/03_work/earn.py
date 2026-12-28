import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,pandas as pd,numpy as np
F=L.facts(); r=np.random.default_rng(1)
def ci(x,c):
    g=[v[c].values for _,v in x.groupby('day')]; s=np.array([v.sum() for v in g]);n=np.array([len(v) for v in g]); i=r.integers(0,len(g),(3000,len(g))); q=s[i].sum(1)/n[i].sum(1); return f"{x[c].mean():+.2f} [{np.percentile(q,5):+.2f},{np.percentile(q,95):+.2f}]"
for p in('last30','early16'):
    for bk in sorted(F.book[F.book.str.startswith('spot_dc12')].unique())+['random_entry']:
        x=F[(F.book==bk)&(F.period==p)]
        if len(x)<100: continue
        d=x.sort_values('t_in').groupby('day').cost.apply(lambda v:((1+v/100).prod()-1)*100)
        print(p,bk,'n',len(x),'lost',(x.cost<=0).sum(),'days lost',(d<=0).sum(),'/',len(d),'straight',f"{(x.how=='STRAIGHT').mean():.0%}",'before',ci(x,'before_cost'),'after',ci(x,'cost'),'costs only',int(x.costs_only.sum()),'| normal',len(x[x.dte>0]),ci(x[x.dte>0],'before_cost'),'| expiry',len(x[x.dte==0]),ci(x[x.dte==0],'before_cost') if (x.dte==0).any() else '','Rs/day on fresh lakh',round(d.mean()*1000))
x=F[F.book.isin(['spot_dc12_t12','spot_dc12_t12_first'])&(F.period=='last30')]; x=x[x.delta.notna()]; k=x.dte>0
for n,m in(('normal',k),('expiry',~k)):
    y=x[m]; print(n,'entry',y.entry.median(),'cost % ',(y.before_cost-y.cost).mean().round(3),'= Nifty points',((y.before_cost-y.cost)/100*y.entry/y.delta.abs()).median().round(2),'win needed',round(-y.cost[y.cost<=0].mean()/(y.cost[y.cost>0].mean()-y.cost[y.cost<=0].mean()),3),'won',round((y.cost>0).mean(),3))
s=x[x.how=='STRAIGHT']; print('straight: best in 10 min after the sale, option %',s.after10.describe().round(1).to_dict(),'share back above cost price',((s.after10>-s.ret)).mean())
z=x[x.dte==0]; h=z.prem300>30; print('expiry prem300>30',h.sum(),z.cost[h].mean(),(z.cost[h]<=0).sum(),'days',z.day[h].nunique(),z[h].groupby('day').cost.agg(['size','mean']).round(1).to_dict('index'),'won big refused',(z.cost[h]>10).sum()); 
e=F[F.book.isin(['spot_dc12_t12','spot_dc12_t12_first'])&(F.period=='early16')&(F.dte==0)]; h=e.prem300>30; print('early',h.sum(),e.cost[h].mean(),e[h].day.nunique(),'rest',e.cost[~h].mean())
for bk in('spot_dc12_t12','spot_dc12_t12_first'): 
    y=x[(x.book==bk)]; d=y.groupby('day').cost.sum().sort_values(); print(bk,'worst days',d.head(3).round(0).to_dict(),'best',d.tail(3).round(0).to_dict())
