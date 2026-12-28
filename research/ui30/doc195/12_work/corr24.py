import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sys,glob,numpy as np
P=['call ATM','call -50','call -100','call +50','put ATM','put +50','put +100','put -50']
def get(n):
    h=json.load(open(f'eight/{n}.json')); a=np.fromfile(f'eight/{n}.bin',np.float32).reshape(-1,h['w']).astype(float); return h,a
def part(X):                                   # number of independent things: (sum of eigenvalues)^2 / sum of squares, of the correlation matrix
    k=X.std(0)>1e-9; C=np.corrcoef(X[:,k].T); l=np.linalg.eigvalsh(C); return (l.sum()**2)/(l**2).sum(), C, l.max()/l.sum()
def off(C): return C[np.triu_indices(len(C),1)]
def one(n,show=False,rng=np.random.default_rng(12)):
    h,a=get(n); f=a[:,2]; c=np.nan_to_num(a[:,3:11]); fm=a[:,11]; m=a[:,12:20]
    r={}; e,C,top=part(c); r['pair']=off(C).mean(); r['eff']=e; r['top']=top
    k=20; ch=c[k:]-c[:-k]; e2,C2,_=part(ch); r['pair5']=off(C2).mean(); r['eff5']=e2       # change over five minutes (20 lines of 15 s)
    ok=np.isfinite(m).all(1)&np.isfinite(fm); e3,C3,t3=part(m[ok]); r['price']=off(C3).mean(); r['effp']=e3; r['pfut']=np.mean([np.corrcoef(m[ok][:,i],fm[ok])[0,1] for i in range(8)])
    s=c.sum(1); g=np.nan_to_num(f); r['fut']=np.corrcoef(s,g)[0,1]; r['fut5']=np.corrcoef(s[k:]-s[:-k],g[k:]-g[:-k])[0,1]
    r['calls_puts']=np.corrcoef(c[:,:4].sum(1),c[:,4:].sum(1))[0,1]; r['calls']=off(np.corrcoef(c[:,:4].T)).mean(); r['puts']=off(np.corrcoef(c[:,4:].T)).mean(); r['cross']=np.corrcoef(c.T)[:4,4:].mean()
    r['same']=h['same']/h['seconds']; r['tested']=h['tested']/h['seconds']; r['absS']=np.abs(s).mean(); r['absEach']=np.abs(c).sum(1).mean(); r['maxS']=np.abs(s).max(); r['absF']=np.abs(g).mean()
    # what unrelated charts of the same slowness would give: each chart's day turned round by its own random amount
    q=[]
    for _ in range(200):
        z=np.column_stack([np.roll(c[:,i],rng.integers(80,len(c)-80)) for i in range(8)]); e0,C0,_=part(z); q.append((off(C0).mean(),e0,np.abs(z.sum(1)).mean()))
    q=np.array(q); r['pair0']=q[:,0].mean(); r['eff0']=q[:,1].mean(); r['absS0']=q[:,2].mean()
    if show: print(n); print(np.round(C,2)); print({k:round(float(v),3) for k,v in r.items()})
    return r
if __name__=='__main__':
    for n in sys.argv[1:]: one(n,True)
