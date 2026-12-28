"""Idea 5 on one-second tape: a broken 12-minute level ran 5+ points, then failed by 3 points -> buy the other side."""
import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np,pandas as pd,bench as B
W='D:/ApexOptions/research/loss30/agents/06_work/'; rng=np.random.default_rng(6); S={'f20_10':(20,10,None,1800),'f10_7':(10,7,None,9999999),'ftrail':(None,7,(8,.7),9999999)}
R=[]; C=[]; miss=0; tot=0
def sell(D,k,i,p):
    tg,hs,tr,mh=p; e=D.ltp[k,i]; z=min(21600,i+mh,B.N-5); q=100*(D.ltp[k,i+1:z]/e-1); ok=np.isfinite(q)&(D.age[k,i+1:z]<=5); h=ok&(q<=-hs)
    if tg: h|=ok&(q>=tg)
    if tr:
        a=pd.Series(q).rolling(30,min_periods=1).mean().values; pk=np.fmax.accumulate(np.nan_to_num(a,nan=-99)); h|=(pk>=tr[0])&(a<=pk*tr[1])
    n=np.where(h)[0]; j=i+1+int(n[0]) if len(n) else z; s=j+1
    while s<B.N-2 and not D.bid[k,s]>0: s+=1
    return (D.bid[k,s]/D.ask[k,i]-1)*100-B.FEES,s
def pick(D,x,i,d,s):
    r='CE' if d>0 else 'PE'; a=round(s/50)*50
    for st in (a,a-50*d,a+50*d):
        k=D.ix.get(f'NIFTY|OPT|{x}|{int(st)}|{r}')
        if k is not None and D.ask[k,i]>5 and D.bid[k,i]>0 and D.age[k,i]<=3: return k,st
    return None
for day in L.ALL:
    D=B.day(day); sp=pd.Series(D.spot).ffill().values; hi=pd.Series(sp).rolling(720,min_periods=720).max().shift(1).values; lo=pd.Series(sp).rolling(720,min_periods=720).min().shift(1).values
    arm=None; free={n:0 for n in S}; x=min(k.split('|')[2] for k in D.keys if '|OPT|' in k)
    for i in range(900+720,21000 if x!=day else 21000):
        s=sp[i]
        if arm:
            d,l,t,run=arm; rel=(s-l)*d; run=max(run,rel); arm=(d,l,t,run)
            if rel<-3 or i-t>300:
                if rel<-3 and run>=5:
                    tot+=1; q=pick(D,x,i+1,-d,s)
                    if q is None: miss+=1
                    else:
                        w=dict(day=day,i=i+1,d=-d,k=q[1],run=run,wait=i-t,exp=x==day)
                        for n,p in S.items():
                            w[n],w[n+'_z']=sell(D,q[0],i+1,p); w[n+'_ok']=i+1>=free[n]
                            if i+1>=free[n]: free[n]=w[n+'_z']
                        R.append(w)
                arm=None
        elif s>hi[i]: arm=(1,hi[i],i,s-hi[i])
        elif s<lo[i]: arm=(-1,lo[i],i,lo[i]-s)
    for _ in range(60):
        i=int(rng.integers(1620,20900)); d=int(rng.choice([-1,1])); q=pick(D,x,i,d,sp[i])
        if q: C.append(dict(day=day,exp=x==day,**{n:sell(D,q[0],i,p)[0] for n,p in S.items()}))
R=pd.DataFrame(R); C=pd.DataFrame(C); R.to_pickle(W+'fail.pkl'); print('signals',tot,'no contract on tape',miss); RU=[]
for n in S:
    g=R[R[n+'_ok']]
    for per,ds in (('last30',L.L30),('early16',L.E16)):
        x=g[g.day.isin(ds)]; c=C[C.day.isin(ds)]; dd=x.groupby('day')[n].apply(lambda v:((1+v/100).prod()-1)*100).reindex(ds).fillna(0); wd=dict(zip(c.groupby('day').size().index,c.groupby('day')[n].mean())); m=x.day.map(wd).mean()
        q=x.groupby('day')[n].agg(['sum','size']).values; b=q[rng.integers(0,len(q),(3000,len(q)))].sum(1); v=b[:,0]/b[:,1]
        for a in ds: RU.append(dict(idea='5_failed_retest_book',setting=n,book='new book',day=a,old_day_pct=0,new_day_pct=round(dd[a],3),changed_trades=int((x.day==a).sum())))
        print(n,per,'trades',len(x),'lost',int((x[n]<=0).sum()),'losing days',int((dd<0).sum()),'avg %+.2f (%+.2f to %+.2f)'%(x[n].mean(),*np.percentile(v,[5,95])),'random same day %+.2f'%m,'odd/even %+.2f %+.2f'%(x[x.day.isin(ds[::2])][n].mean(),x[x.day.isin(ds[1::2])][n].mean()),'day %+.2f'%dd.mean(),'without best day %+.2f'%((dd.sum()-dd.max())/(len(ds)-1)),'expiry %+.2f n=%d, other %+.2f'%(x[x.exp][n].mean(),x.exp.sum(),x[~x.exp][n].mean()),'without best2 %+.2f'%((x[n].sum()-x[n].nlargest(2).sum())/(len(x)-2)))
pd.DataFrame(RU).to_csv(W+'rules5.csv',index=False)
