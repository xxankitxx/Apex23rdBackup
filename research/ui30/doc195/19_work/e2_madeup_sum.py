"""Made-up days: what each version of the control says where the truth is zero. Whole days redrawn; the draws of one day stay together."""
from hdr import *
X=np.concatenate([np.load(p) for p in sorted(glob.glob(W+'mk_*.npy'))]); n_draw=len({os.path.basename(p)[3] for p in glob.glob(W+'mk_*.npy')})
di=X[:,0].astype(int); exp=X[:,2]>0; kind=X[:,3]; G=X[:,5:8]; C={'A any moment of the day':X[:,8:11],'N1 next later moment':X[:,11:14],'N5 first five later':X[:,14:17],'NA all later':X[:,17:20]}
r=np.random.default_rng(3); ed=np.unique(di[exp]); od=np.unique(di[~exp]); print(len(X),'rows, draws',n_draw)
wt=np.zeros((4000,40),np.float32)
for p in (ed,od):
    if len(p): k=p[r.integers(0,len(p),(4000,len(p)))]; [np.add.at(wt,(np.arange(4000),k[:,j]),1) for j in range(len(p))]
def ci(v,m):
    ok=m&np.isfinite(v); S=np.bincount(di[ok],v[ok].astype(float),40); N=np.bincount(di[ok],minlength=40).astype(float); b=(wt@S)/np.maximum(wt@N,1); return '%+.3f (%+.3f to %+.3f) se %.3f n %d'%(S.sum()/N.sum(),*np.percentile(b,[2.5,97.5]),b.std(),ok.sum())
for nm,m in (('ORDINARY DAYS, at once',(kind==0)&~exp),('ORDINARY DAYS, after 60 s',(kind==1)&~exp),('EXPIRY DAYS, at once',(kind==0)&exp),('EXPIRY DAYS, after 60 s',(kind==1)&exp),('ALL, at once',kind==0)):
    print(nm)
    for h,t in enumerate((1,3,10)):
        print('  %2d min | break itself'%t,ci(G[:,h],m))
        for c,v in C.items(): print('         ',c.ljust(24),'itself',ci(v[:,h],m),'| break minus it',ci(G[:,h]-v[:,h],m))
