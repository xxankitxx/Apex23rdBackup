import sys;sys.path.insert(0,'D:/ApexOptions/research/loss30');import tools as L,pandas as pd,numpy as np,csv
B=L.B;F=L.facts();rng=np.random.default_rng(8)
TW='c20_9y fx_c20_9y ts_c20_9y rx_c20_9y thr_sis thr_hw c20_9x random_entry'.split()
F=F[F.book.isin(TW)].copy().sort_values(['day','t_in'])
sm={}
def feat(r):
    D=B.day(r.day);k=D.ix.get(B.key(r));i=D.sec(r.t_in)
    if k is None or i<70:return dict(res=np.nan)
    S=pd.Series(D.spot[max(0,i-1200):i+1].astype(float)).ffill().values if False else D.spot
    g=1 if r.rr=='CE' else -1;now=np.nanmean(S[i-5:i]);old=np.nanmean(S[i-65:i-60]);m=np.nanmean((D.bid[k,i-65:i-60]+D.ask[k,i-65:i-60])/2);de=abs(r.delta) if r.delta==r.delta else .55
    return dict(res=(r.ask-m-de*g*(now-old))/r.ask*100)
F['res']=[feat(r)['res'] for r in F.itertuples()]
# B: level margin
F['marg']=np.nan
for (b,d),g in F[(F.dte==0)].groupby(['book','day']):
    D=B.day(d);S=pd.Series(D.spot.astype(float)).ffill().ewm(alpha=.2,adjust=False).mean().values;fail={}
    for r in g.itertuples():
        i,z=D.sec(r.t_in),D.sec(r.t_out);s=1 if r.rr=='CE' else -1
        if r.rr in fail:F.loc[r.Index,'marg']=(S[i]-fail[r.rr])*s
        if r.cost<=0:
            q=(S[i:z+1]*s).max();fail[r.rr]=max(q*1.,(fail[r.rr]*s if r.rr in fail else -9e9))*s
F.to_pickle('feat.pkl')
out=[]
def test(name,st,X,ref,book,period,nd=2000):
    ds=sorted(set(X.day));dd=lambda x:x.groupby('day').cost.apply(lambda v:((1+v/100).prod()-1)*100).reindex(ds).fillna(0)
    a,b=dd(X),dd(X[~ref]);z=(b-a).values;n=int(ref.sum());R=X[ref]
    if period=='last30':
        for d in ds:out.append((name,st,book,d,round(a[d],2),round(b[d],2),int(ref[X.day==d].sum())))
    r=[]
    for _ in range(nd if period=='last30' else 300):
        m=np.zeros(len(X),bool);m[rng.choice(len(X),n,replace=False)]=1;r.append((dd2(X,~m)-dd2(X,np.ones(len(X),bool))))
    odd=[i for i,d in enumerate(ds)if L.ALL.index(d)%2==0];ev=[i for i in range(len(ds)) if i not in odd]
    print(f"{name:9s}{st!s:5s}{book:12s}{period:7s} n{len(X)} ref {n} on {R.day.nunique()}d: losers {int((R.cost<=0).sum())} winners {int((R.cost>0).sum())} avg {R.cost.mean():+.2f} kept {X[~ref].cost.mean():+.2f} | day gain {z.mean():+.2f} odd {z[odd].mean() if odd else 0:+.2f} even {z[ev].mean() if ev else 0:+.2f} noBest {(z.sum()-z.max())/max(1,len(z)-1):+.2f} beats random {np.mean(np.array(r)<z.sum())*100:.0f}% (rnd {np.mean(r)/len(ds):+.2f})")
def dd2(X,m):
    lg=np.log1p(X.cost.values/100)*m;c=X.day.factorize()[0];return ((np.exp(np.bincount(c,lg))-1)*100).sum()
for b,p in(('c20_9y','last30'),('c20_9x','early16'),('c20_9y','early16'),('thr_sis','last30'),('thr_hw','last30'),('random_entry','last30'),('random_entry','early16')):
    X=F[(F.book==b)&(F.period==p)].reset_index(drop=True)
    for x in(4,7,10):test('A ahead',x,X,(X.res>=x).values,b,p)
    if b[0]=='c':
        E=X[X.dte==0].reset_index(drop=True)
        for x in(4,7,10):test('A exp',x,E,(E.res>=x).values,b,p,500) if p!='last30' else test('A exp',x,E,(E.res>=x).values,b,'l30exp',500)
        for x in(0,5,10):test('B level',x,X,(X.marg<x).values,b,p)
        for x in(.25,.30,.35):test('F spread',x,X,((X.dte==0)&(X.spread_pct>=x)).values,b,p)
csv.writer(open('rules_a.csv','w',newline='')).writerows(out)
Y=F[(F.book=='c20_9y')&(F.dte==0)];q=Y.res.rank(pct=True)
for lo in np.arange(0,1,.2):
    m=(q>lo)&(q<=lo+.2);print('res quint',round(Y.res[m].median(),1),m.sum(),'lost',(Y.cost[m]<=0).sum(),round(Y.cost[m].mean(),2),'dip60',round(Y.dip60[m].median(),1),'straight',(Y.how[m]=='STRAIGHT').sum())
print(np.corrcoef(Y.res.fillna(0),Y.prem60.fillna(0)))
