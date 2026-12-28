"""Idea 8 made harder: decided at second i on the prices then shown, bought s seconds later (both the book's contract and the neighbour). Also quote age, shares on offer, how long the gap lasts."""
from a import *
X,F=load(); X=X[X.fairgap.notna()]; E=F.drop_duplicates('trade').merge(L.facts()[['trade','expiry']].drop_duplicates('trade'),on='trade').set_index('trade').expiry; R=[]
for d,g in X.groupby('day'):
    z=np.load(L.B.H+f'px/{d}.npz'); ix={str(k):i for i,k in enumerate(z['keys'])}; a=z['a']; ag=z['age']
    for r in g.itertuples():
        gi,go=r.fairgap-r.fg_in,r.fairgap-r.fg_out; sd=1 if r.rr=='CE' else -1; e=E[r.trade]
        ci,co=np.isfinite(gi),np.isfinite(go)
        if not(ci or co): continue
        up=co and (not ci or go>gi); gap=go if up else gi
        if gap<.25: continue
        j=ix[f'NIFTY|OPT|{e}|{int(r.strike)}|{r.rr}']; n=ix[f'NIFTY|OPT|{e}|{int(r.strike)+(50 if up else -50)*sd}|{r.rr}']; i,Z=int(r.i),int(r.z); q=dict(trade=r.trade,kind=r.kind,day=d,exp=r.exp,up=up,gap=gap,age_j=ag[j,i],age_n=ag[n,i],qty=a[n,i,4],qty_j=a[j,i,4],ask=a[n,i,3],cost=r.cost,z=Z,i=i)
        for s in (0,1,2,3,5,10):
            if i+s>=Z: continue
            q[f'j{s}']=(a[j,Z,1]/a[j,i+s,3]-1)*100-.3; q[f'n{s}']=(a[n,Z,1]/a[n,i+s,3]-1)*100-.3; q[f'mid{s}']=((a[j,i+s,1]+a[j,i+s,3])/(a[j,i,1]+a[j,i,3])-(a[n,i+s,1]+a[n,i+s,3])/(a[n,i,1]+a[n,i,3]))*100
        R.append(q)
R=pd.DataFrame(R); R.to_pickle(W+'late.pkl'); R['p']=np.where(R.day.isin(L.L30),'L30','E16')
print(R.groupby('kind')[['age_j','age_n','qty','qty_j']].describe(percentiles=[.1,.5,.9]).T.round(1).to_string())
for k in ('book','random'):
  for e in (True,False):
    for th in (.25,.5,1.):
        x=R[(R.kind==k)&(R.exp==e)&(R.gap>=th)&(R.p=='L30')]; y=R[(R.kind==k)&(R.exp==e)&(R.gap>=th)&(R.p=='E16')]
        print(k,'EXP' if e else 'oth',th,'n',len(x),'days',x.day.nunique(),' '.join(f"+{s}s {(x[f'n{s}']-x[f'j{s}']).mean():+.2f}/vs now {(x[f'n{s}']-x.j0).mean():+.2f}/E16 {(y[f'n{s}']-y[f'j{s}']).mean():+.2f}" for s in (0,1,2,3,5,10)))
x=R[(R.exp==False)&(R.gap>=.5)]; x=x.assign(ab=pd.cut(x.age_j,[-1,0,1,2,5,1e9]),nb=pd.cut(x.age_n,[-1,0,1,2,5,1e9])); x['d1']=x.n1-x.j1; x['d0']=x.n0-x.j0
print(x.groupby('ab',observed=True)[['d0','d1']].agg(['size','mean']).round(2)); print(x.groupby('nb',observed=True)[['d0','d1']].agg(['size','mean']).round(2))
