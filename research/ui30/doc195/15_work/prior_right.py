"""Previous-day lines only: keep those that equal the option's real high, low or last price of the day before (within 0.5 %). Looked at afterwards.
Steps: flag <first file> <last file> | result"""
from compare import *
from rebuild import Lev
if sys.argv[1]=='flag':
    t0=time.time(); fs=names(2)
    for i in range(int(sys.argv[2]),int(sys.argv[3])):
        z=np.load(fs[i],allow_pickle=False); M=z['meta']; K=[str(k) for k in z['keys']]; F=np.full(len(M),-1)          # -1 not a previous-day line or cannot be checked, 0 wrong, 1 right
        for di in sorted(set(M[:,0].astype(int))):
            if di==0: continue
            d=Day(DAYS[di-1]); real={}
            for r in np.flatnonzero((M[:,0]==di)&(M[:,9]==0)&((M[:,7].astype(int)&8)>0)):
                key=K[int(M[r,1])]
                if key not in d.ix: continue
                if key not in real:
                    j=d.ix[key]; L=Lev(d.a[j][:,0],d.age[j]); real[key]=[L.hi[-1],L.lo[-1],L.x[-1]] if L.ok else []
                if real[key]: F[r]=min(abs(M[r,12]/v-1) for v in real[key])<=.005
            del d
        np.save(H+f'prior_{i:02d}.npy',F.astype(np.int8)); print(i,'right',int((F==1).sum()),'wrong',int((F==0).sum()),f'{time.time()-t0:.0f}s')
else:
    F=Fam(); acc={}; xs,ys=np.load(H+'curve2.npy'); p=lambda v:np.interp(np.log(np.maximum(v,.5)),xs,ys)
    for i,f in enumerate(names(2)):
        z=np.load(f,allow_pickle=False); g=np.load(H+f'prior_{i:02d}.npy'); k=(z['meta'][:,9]==0)&((z['meta'][:,7].astype(int)&8)>0); M,X,n,g=z['meta'][k],z['X'][k].astype(float),z['n'][k],g[k]
        for c in 'ABC':
            Cn,ok=control(M,X,n,c,p)
            for nm,sel in (('previous day, right',g==1),('previous day, wrong',g==0),('previous day, unknown',g==-1)): q=acc.setdefault((2,c,nm),[0,0]); q[0]=q[0]+sums(M,X,Cn,sel&ok); q[1]+=int((sel&ok).sum())
    for k,(S,N) in acc.items(): F.add(k,S,N)
    F.done(); print(len(F.name)*4,'comparisons, yardstick',round(F.crit,2)); show(table(F,H+'check_prior.csv'))
