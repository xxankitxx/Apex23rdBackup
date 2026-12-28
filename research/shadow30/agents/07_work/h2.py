from lib import *
import pickle
h=pd.read_pickle('h.pkl'); P=pickle.load(open('r1.pkl','rb')); Y=pd.DataFrame(P['Y'],columns='day t_in cost tag'.split()); rng=np.random.default_rng(2); rl=pd.read_csv('rules.csv'); rl=rl[rl.idea!='H']; add=[]
def dd(x,ds): return Q.daily(x).reindex(ds).fillna(0)
for mn in (8,11,13):
    bad=h[h.age>mn*60]; n=Y[~Y.t_in.isin(bad.t_in)]
    for nm,ds in (('30',Q.L30),('early',Q.E16)):
        a,b=dd(Y,ds),dd(n,ds); z=(b-a).values; x=bad[bad.day.isin(ds)]; pool=h[h.day.isin(ds)]; r=[pool.cost.sample(len(x),random_state=q).sum() for q in range(2000)]; m=[z[rng.integers(0,len(z),len(z))].mean() for _ in range(2000)]
        print(mn,nm,'gain %+.2f (%.2f to %.2f) odd %+.2f even %+.2f 1st %+.2f 2nd %+.2f w/o best %+.2f better %d worse %d'%(z.mean(),*np.percentile(m,[5,95]),z[::2].mean(),z[1::2].mean(),z[:len(z)//2].mean(),z[len(z)//2:].mean(),(z.sum()-z.max())/(len(z)-1),(z>0).sum(),(z<0).sum()),'refused %d on %d d won %d lost %d avg %.2f'%(len(x),x.day.nunique(),(x.cost>0).sum(),(x.cost<=0).sum(),x.cost.mean()),'random as good %.0f%%'%(100*np.mean(np.array(r)<=x.cost.sum())),'losing days %d->%d'%((a<0).sum(),(b<0).sum()))
        if nm=='30': add+=[('H',f'c20_9y + refuse impulse older than {mn} min','c20_9y',d,round(a[d],3),round(b[d],3),int((x.day==d).sum())) for d in ds]
pd.concat([rl,pd.DataFrame(add,columns=rl.columns)]).to_csv('rules.csv',index=False)
O,_=pickle.load(open('two_norm.pkl','rb')); p=pd.DataFrame(O['PB'],columns='d m s v'.split()); p['age']=[r[3] for r in O['PB age']]; ds=sorted({r[0] for r in O['rndN']})
print(p.groupby(pd.cut(p.age,[-1,3,5,8,11,13,15])).v.agg(['size','mean','sum']).round(2)); 
for mn in (8,11,13):
    x=p[p.age>mn]; z=-x.groupby('d').v.sum().reindex(ds).fillna(0).values; m=[z[rng.integers(0,len(z),len(z))].mean() for _ in range(3000)]; r=[p.v.sample(len(x),random_state=q).sum() for q in range(2000)]; k=len(z)//2
    print('two years',mn,'refused %d on %d d won %d lost %d avg %.2f'%(len(x),x.d.nunique(),(x.v>0).sum(),(x.v<=0).sum(),x.v.mean()),'gain/day %+.2f (%.2f to %.2f) odd %+.2f even %+.2f 1st %+.2f 2nd %+.2f w/o best %+.2f'%(z.mean(),*np.percentile(m,[5,95]),z[::2].mean(),z[1::2].mean(),z[:k].mean(),z[k:].mean(),(z.sum()-z.max())/(len(z)-1)),'random as good %.1f%%'%(100*np.mean(np.array(r)<=x.v.sum())),'kept avg %.2f n %d'%(p[p.age<=mn].v.mean(),(p.age<=mn).sum()))
T=Q.t30(); X=pd.concat([Q.early(),T]); X=X[(X.dte>0)&(X.day>='2026-11-04')]; s=X[X.book=='c20_9s']; x=X[X.book=='c20_9x']; ref=x[[not ((s.day==r.day)&((s.t_in-r.t_in).abs()<=6)).any() for r in x.itertuples()]]; print('c20_9x trades c20_9s did not take: n %d days %d won %d avg %.2f (30: %.2f n%d)'%(len(ref),ref.day.nunique(),(ref.cost>0).sum(),ref.cost.mean(),ref[ref.day.isin(Q.L30)].cost.mean(),ref.day.isin(Q.L30).sum()))
# expiry trades refused by the family's other vetoes: rebuilt trigger vs taken
print('expiry days, 1%-99% Nifty range and net travel'); 
for d in ('2026-11-17','2026-11-23','2026-12-01','2026-12-08','2026-12-15','2026-12-22'):
    D=B.day(d); q=D.spot[960:23400]; q=q[np.isfinite(q)&(q>0)]; mi=q[::60]; print(d,'range %.0f net %.0f travel per minute %.1f'%(np.percentile(q,99.9)-np.percentile(q,.1),q[-1]-q[0],np.abs(np.diff(mi)).mean()),'min %.0f max %.0f'%(q.min(),q.max()))
y=T[T.book=='c20_9y']; e=y[y.dte==0]
for d,g in e.groupby('day'): g=g.sort_values('t_in'); fl=(g.rr!=g.rr.shift()).sum()-1; print(d,'trades',len(g),'side changes',fl,'before 12:00 %.0f after %.0f'%(g[g.t_in.map(hm)<'12:00'].cost.sum(),g[g.t_in.map(hm)>='12:00'].cost.sum()),'first %.1f'%g.cost.iloc[0])
print('faults: 13 Nov',y[y.day=='2026-11-13'][['t_in','cost']].assign(t=y.t_in.map(hm)).drop(columns='t_in').values.tolist(),'3 Dec',y[y.day=='2026-12-03'].cost.tolist())
