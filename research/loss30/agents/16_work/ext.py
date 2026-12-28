"""px day plus every at-hand option of the fastlab day (row f = px second f+899), so the opposite option can be bought too."""
import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np, functools
@functools.lru_cache(1)
def day(d):
    D=L.B.Day(d); Z=np.load(f'D:/ApexOptions/data/research/fastlab/{d}.npz',allow_pickle=True); o=Z['opt']; ex=str(Z['expiry']); new=[];B=[];A=[]
    for a,K in enumerate(Z['K']):
        for c,r in enumerate(('CE','PE')):
            k=f'NIFTY|OPT|{ex}|{int(K)}|{r}'
            if k in D.ix or np.isfinite(o[:,a,c,0]).mean()<.9: continue
            b=np.full(24600,np.nan,np.float32); q=b.copy(); b[899:899+22501]=o[:,a,c,0]; q[899:899+22501]=o[:,a,c,1]; b[23400:]=b[23399]; q[23400:]=q[23399]; new.append(k);B.append(b);A.append(q)
    n=len(D.keys); D.opt_keys=set(D.ix)|set(new); D.ex=ex
    for i,k in enumerate(new): D.ix[k]=n+i
    if new:
        B=np.array(B);A=np.array(A); D.bid=np.vstack([D.bid,B]); D.ask=np.vstack([D.ask,A]); D.ltp=np.vstack([D.ltp,(A+B)/2]); z=np.full_like(B,np.nan); D.bidq=np.vstack([D.bidq,z]); D.askq=np.vstack([D.askq,z]); D.age=np.vstack([D.age,z*0])
    return D
def mirror(D,s,K,rr,ex):
    """opposite option as far from the money as this one is now; None when not on the tape"""
    q='PE' if rr=='CE' else 'CE'; k0=round((2*D.spot[s]-K)/50)*50
    for dk in (0,50,-50,100,-100,150,-150,200,-200):
        k=f'NIFTY|OPT|{ex}|{int(k0+dk)}|{q}'
        if k in D.ix and D.bid[D.ix[k],s]>0 and D.ask[D.ix[k],s]>0: return k0+dk,q,D.ix[k]
    return None
