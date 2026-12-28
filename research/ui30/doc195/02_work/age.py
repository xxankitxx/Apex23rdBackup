import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; S=pd.read_pickle(W+'acct2.pkl'); Z=np.load(W+'hold.npz'); X=Z['x']; off=Z['off']; meta=Z['meta']
rows=[]
for n,(q,i,j,a,base) in enumerate(meta):
    x=X[off[n]:off[n+1]].astype(float); sec=np.arange(len(x))+a; r=S.loc[q]
    l,b,bq,k,kq=np.round(x[:,0],2),np.round(x[:,1],2),x[:,2],np.round(x[:,3],2),x[:,4]; ag=x[:,5]; sp=x[:,6]
    with np.errstate(invalid='ignore'): two=(b>0)&(k>=b)&(bq>0)&(kq>0)&(k<=b*1.05)
    rep=np.r_[False,(np.diff(b)==0)&(np.diff(k)==0)&(np.diff(bq)==0)&(np.diff(kq)==0)]
    # seconds since the bid/ask/sizes last changed
    ch=np.where(~rep,np.arange(len(x)),0); qa=np.arange(len(x))-np.maximum.accumulate(ch)
    mid=(b+k)/2; busy=np.full(len(x),np.nan); 
    if len(x)>10: busy[5:-5]=np.abs(sp[10:]-sp[:-10])
    path=np.full(len(x),np.nan); dm=np.abs(np.diff(mid,prepend=mid[0]))/mid*100; c=np.convolve(dm,np.ones(11),'same'); path=c
    inn=(sec>i)&(sec<j)
    rows.append(pd.DataFrame(dict(n=n,q=q,day=r.day,s=sec[inn],age=ag[inn],two=two[inn],rep=rep[inn],qa=qa[inn],busy=busy[inn],path=path[inn],spread=100*(k-b)[inn]/mid[inn])))
D=pd.concat(rows,ignore_index=True); D['m']=D.day.str[5:7]; N=len(D)
print('held interior seconds of the 334 trades',N); f=D.age==0
print('no packet that second (thrown away):',int((~f).sum()),f'= {100*(~f).mean():.1f} %;  of these still a good two-sided quote {100*D.two[~f].mean():.1f} %;  age 1 s {100*(D.age[~f]==1).mean():.1f} %, 2-5 s {100*((D.age[~f]>1)&(D.age[~f]<=5)).mean():.1f} %, over 5 s {100*(D.age[~f]>5).mean():.1f} %')
print('with a packet but refused for price or size:',int((f&~D.two).sum()))
print('by month, share thrown away %:',(100*(~f).groupby(D.m).mean()).round(1).to_dict())
g=f&D.two; print(f'KEPT seconds whose bid, ask and both sizes only repeat the second before: {100*D.rep[g].mean():.1f} %; quote age in kept seconds: 0 s {100*(D.qa[g]==0).mean():.1f} %, 1 s {100*(D.qa[g]==1).mean():.1f} %, 2 s {100*(D.qa[g]==2).mean():.1f} %, 3 s and more {100*(D.qa[g]>=3).mean():.1f} %')
print('THROWN seconds, age of the quote: 1 s',round(100*(D.qa[~f]==1).mean(),1),'% 2 s',round(100*(D.qa[~f]==2).mean(),1),'% 3+ s',round(100*(D.qa[~f]>=3).mean(),1),'%')
print('\nIs what remains busier? Nifty move over the 10 s round each second, points; option path over 11 s, %; spread %')
for nm,m in (('kept',g),('thrown away',~f)): print(f'  {nm:12} Nifty mean {D.busy[m].mean():.2f} median {D.busy[m].median():.2f} | option path mean {D.path[m].mean():.2f} | spread mean {D.spread[m].mean():.3f}')
# within the same trade, whole days resampled
t=D.assign(k=g,x=~f).groupby('q').apply(lambda z: pd.Series(dict(day=z.day.iloc[0],b1=z.busy[z.k].mean(),b0=z.busy[z.x].mean(),p1=z.path[z.k].mean(),p0=z.path[z.x].mean(),drop=z.x.mean(),n=len(z)))).dropna()
rng=np.random.default_rng(195)
for a,b,nm in (('b1','b0','Nifty move'),('p1','p0','option path')):
    d=(t[a]-t[b]); gd=[v.values for _,v in d.groupby(t.day)]; o=[np.mean(np.concatenate([gd[z] for z in rng.integers(0,len(gd),len(gd))])) for _ in range(3000)]
    print(f'  same trade, kept minus thrown, {nm}: mean {d.mean():+.3f} on a level of {t[b].mean():.3f} ({100*d.mean()/t[b].mean():+.1f} %), 95 % by days {np.quantile(o,.025):+.3f} to {np.quantile(o,.975):+.3f}; trades {len(d)}')
h=(D.s//3600)+9; print('\nshare thrown away by hour:',(100*(~f).groupby(h).mean()).round(1).to_dict())
q5=pd.qcut(D.busy.rank(method='first'),5,labels=False); print('share thrown away from the calmest to the busiest fifth of seconds:',(100*(~f).groupby(q5).mean()).round(1).tolist())
D[['q','s','age','two','rep','qa']].to_pickle(W+'age.pkl')
