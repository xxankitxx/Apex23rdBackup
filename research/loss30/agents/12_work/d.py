import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,numpy as np,pandas as pd
F=L.facts(); X=F[F.book.str[:3].isin(['n01','n02','n06'])&(F.period=='last30')&(F.book!='n01_ctl_price_ind')].copy(); rng=np.random.default_rng(2); odd=set(L.L30[::2])
Z=F[(F.period=='last30')&~F.book.str[:3].isin(['n01','n02','n06'])].drop_duplicates('trade')
def gap(U,m):
    g=pd.DataFrame(dict(d=U.day,a=U.cost.where(m),an=m*1.,b=U.cost.where(~m),bn=(~m)*1.)).groupby('d').sum().values; r=rng.integers(0,len(g),(2000,len(g))); q=g[r].sum(1); return '(%.2f,%.2f)'%tuple(np.nanpercentile(q[:,0]/q[:,1]-q[:,2]/q[:,3],[5,95]))
LIM=dict(prem60=.8,vs_avg10=.8,slip_pct=.8,spread_pct=.8,iv_rise=.8)
for nm,U in(('my 8',X),('breadth',X[X.book=='n06_ctl_breadth']),('all other books',Z)):
    for z,V in(('all',U),('expiry',U[U.dte==0]),('other days',U[U.dte>0])):
        for k in ['dear']+list(LIM):
            m=V.dear if k=='dear' else V[k]>=F[F.period=='last30'].drop_duplicates(['day','rr','strike','t_in'])[k].quantile(.8)
            o=V.day.isin(odd); print(nm,z,k,'n',int(m.sum()),'cost',round(V.cost[m].mean(),2),'rest',round(V.cost[~m].mean(),2),gap(V,m),'odd',round(V.cost[m&o].mean()-V.cost[~m&o].mean(),2),'even',round(V.cost[m&~o].mean()-V.cost[~m&~o].mean(),2),'winners among them',round((V.cost[m]>0).mean()*100))
X['ex']=X.dte==0; g=X.groupby(['book','ex']); print(g.agg(n=('cost','size'),lost=('cost',lambda v:(v<=0).sum()),avg=('cost','mean'),s=('cost','sum')).round(2))
R=pd.read_csv('D:/ApexOptions/research/shadow30/agents/12_work/data/real.csv'); sys.path.insert(0,'D:/ApexOptions/research/loss30/agents/12_work')
SP=np.array([0,5,10,20,30,60]); A=[]
for d,g in X.groupby('day'):
    D=L.B.day(d)
    for r in g.itertuples():
        i=D.sec(r.t_in); o=D.sec(r.t_out); s=1 if r.rr=='CE' else -1; w=(D.spot[i:o+1]-D.spot[i])*s; k=D.ix[L.B.key(r)]; e=D.bid[k,i:o+1]
        A.append((r.book,r.how,r.dear,np.nanmax(w),w[-1],o-i,(D.spot[i]-D.spot[max(0,i-3)])*s,(D.ask[k,i]/D.ask[k,i-3]-1)*100 if D.ask[k,i-3]>0 else np.nan,(D.spot[i]-D.spot[i-60])*s,r.cost))
A=pd.DataFrame(A,columns='book how dear best end sec n3 a3 n60 cost'.split()); S=A[A.how=='STRAIGHT']
print(S.groupby('book').agg(n=('best','size'),best=('best','median'),end=('end','median'),sec=('sec','median'),never1=('best',lambda v:(v<1).mean()),in30=('sec',lambda v:(v<=30).mean()),n60=('n60','median')).round(2))
print('option jumped >=1% in last 3 s:',(A.a3>=1).sum(),A.cost[A.a3>=1].mean(),A.cost[~(A.a3>=1)].mean(),'jump w/o nifty',((A.a3>=1)&(A.n3<1)).sum(),A.cost[(A.a3>=1)&(A.n3<1)].mean()); print(A.groupby('how').agg(a3=('a3','mean'),n60=('n60','mean'),n3=('n3','mean')))
T=X.groupby('trade').book.agg(['size']); print('distinct',len(T),'dups',(T['size']>1).sum()); D2=X.drop_duplicates('trade'); print('distinct lost',(D2.cost<=0).sum(),D2.how.value_counts().to_dict(),'costs_only',D2.costs_only.sum())
print('fav days', X.groupby('day').cost.agg(['size','mean','sum']).round(2).sort_values('sum').head(4))
