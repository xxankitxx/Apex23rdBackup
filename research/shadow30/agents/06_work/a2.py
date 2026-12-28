import pandas as pd,numpy as np
R=pd.read_pickle('two.pkl'); rng=np.random.default_rng(2); ds=sorted(R.day.unique()); h=ds[len(ds)//2]
def ci(v,day):
    s=v.groupby(day).agg(['sum','size']); s=s.to_numpy(); i=rng.integers(0,len(s),(2000,len(s))); q=s[i,0].sum(1)/s[i,1].sum(1); return '(%+.2f to %+.2f)'%tuple(np.percentile(q,[2.5,97.5]))
E=['base','ts','mh15','tt8','st20','cushion','tt8+mh15','tt8+ts','tt8+mh15+ts']
for k in('pb','ret'):
    x=R[R.kind==k]; print(k,len(x),x.day.nunique())
    for e in E: d=x[e]-x.base; print(f"  {e:12} mean {x[e].mean():+.2f} lost {(x[e]<=0).sum()} half1 {x[e][x.day<h].mean():+.2f} half2 {x[e][x.day>=h].mean():+.2f} vs base {d.mean():+.2f} {ci(d,x.day)} winners lost {((x.base>0)&(x[e]<=0)).sum()} losers saved {((x.base<=0)&(x[e]>0)).sum()}")
x=R[R.kind=='fill']
for e in ['f10/7','f10/7c','f15/7','f20/10','ftrail']:
    d=x[e]-x['f10/7']; print(f"fill {e} mean {x[e].mean():+.2f} {ci(x[e],x.day)} h1 {x[e][x.day<h].mean():+.2f} h2 {x[e][x.day>=h].mean():+.2f} vs {d.mean():+.2f} {ci(d,x.day)} lost {(x[e]<=0).sum()}/{len(x)}")
for lab,k in (('45',x.t45),('day',x.t0),('both',x.t45&x.t0)):
    k=k.astype(bool); y=x['f10/7']; q=(y*np.where(k,1/k.mean(),-1/(~k).mean())); print('trend',lab,'with',k.sum(),round(y[k].mean(),2),'against',round(y[~k].mean(),2),'diff',ci(q,x.day),'h1',round(y[k&(x.day<h)].mean()-y[~k&(x.day<h)].mean(),2),'h2',round(y[k&(x.day>=h)].mean()-y[~k&(x.day>=h)].mean(),2))
v=R[R.rev.notna()]; print('rev any',len(v),v.rev.mean().round(2),ci(v.rev,v.day),'random',v.ctl.mean().round(2)); v=v[v.orig.astype(bool)]; print('rev origin',len(v),v.rev.mean().round(2),ci(v.rev,v.day),'random',v.ctl.mean().round(2))
