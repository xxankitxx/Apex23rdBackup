"""Sums of the two earlier years: the 48 comparisons of the design, corrected together, whole days redrawn."""
from hdr import *
P=sorted(glob.glob(W+'y_*.npy')); X=[]
for p in P: x=np.load(p); x[:,0]+=10000*('_ord_' in p); X.append(x)
X=np.concatenate(X); u,di=np.unique(X[:,0],return_inverse=True); ex=X[:,1]>0; ce=X[:,2]>0; kd=X[:,3]>0; cost=np.where(ex,.76,.51); r=np.random.default_rng(8); isx=np.array([ex[di==i][0] for i in range(len(u))]); w=np.zeros((5000,len(u)),np.float32)
for part in (np.flatnonzero(isx),np.flatnonzero(~isx)):
    if len(part):
        k=part[r.integers(0,len(part),(5000,len(part)))]
        for j in range(len(part)): np.add.at(w,(np.arange(5000),k[:,j]),1)
hd=np.array([u[i]%10000 for i in range(len(u))]); res=[]; dr=[]; f=lambda v:'%+.2f'%v
print(len(X),'purchases;',int((~isx).sum()),'ordinary and',int(isx.sum()),'expiry days')
for e in (True,False):
    if not (ex==e).any(): continue
    med=np.median(np.unique(X[ex==e,0]))
    for nm,g in (('all',ce|~ce),('calls',ce),('puts',~ce)):
        for way in (False,True):
            for i,mi in enumerate((3,10)):
                for q in ('after charges','minus later'):
                    m=(ex==e)&g&(kd==way); v=X[m,5+i]-cost[m] if q=='after charges' else X[m,5+i]-X[m,7+i]; ok=np.isfinite(v); d,v=di[m][ok],v[ok].astype(float); S=np.bincount(d,v,len(u)); N=np.bincount(d,minlength=len(u)).astype(float); est=S.sum()/N.sum(); b=(w@S)/np.maximum(w@N,1); se=b.std(); h=X[m,0][ok]<=med
                    res.append((e,nm,way,mi,q,len(v),int((N>0).sum()),int((v<=0).sum()),est,*np.percentile(b,[2.5,97.5]),se,v[h].mean(),v[~h].mean())); dr.append(np.abs(b-est)/se)
mx=np.array(dr).max(0); q95=np.percentile(mx,95); print(len(res),'comparisons, yardstick',round(q95,2))
for e,nm,way,mi,q,n,nd,lost,est,lo,hi,se,h1,h2 in res:
    print(f"{'expiry ' if e else 'ordinary'} {nm:5s} {'stayed 1 min' if way else 'at once     '} {mi:2d} min {q:13s} n {n:6d} days {nd:3d}"+(f" lost {lost} ({100*lost/n:.0f} %)" if q=='after charges' else '')+f" {f(est)} ({f(lo)} to {f(hi)}) p {(mx>=abs(est)/se).mean():.3f} halves {f(h1)} {f(h2)} sees {2.8*se:.2f}")
