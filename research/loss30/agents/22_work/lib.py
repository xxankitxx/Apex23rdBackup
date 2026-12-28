import sys,os; sys.path.insert(0,'D:/ApexOptions/research/loss30'); os.chdir('D:/ApexOptions/research/loss30/agents/22_work')
import tools as L,numpy as np,pandas as pd,functools,itertools,pickle
FOUR='apex_edge orb_right c20_9y noise_brk'.split(); PAIR=FOUR[:2]
FAM='apex_edge orb_right spot_dc12_t12 spot_dual lvl_trail t28_core c20_9y sq_expand rev_fbreak ch_break adv_expand noise_brk futures_only straddle_spike fade_switch premium_momentum n01_absorb n02_relax n06_lead s01_transmit s03_recruit p02_clock p05_adaptive spot_ft_prem10 itm_vw orbfade'.split()
DAYS=L.ALL; ND=len(DAYS); IX={d:i for i,d in enumerate(DAYS)}; I30=[IX[d] for d in L.L30]; I16=[IX[d] for d in L.E16]
@functools.lru_cache(None)
def tr(pool,d):   # same walk as L.acct, without its overhead
    S=sorted(((r['a'],n,r) for n,b in enumerate(pool) for r in L.legs(b,d)),key=lambda x:x[:2]); free=-1; o=[]
    for a,n,r in S:
        if a>=free: o.append(r); free=r['z']
    return o
@functools.lru_cache(None)
def dd(pool,d):
    c=[t['cost'] for t in tr(pool,d)]; return (np.prod([1+x/100 for x in c])-1)*100,len(c),sum(x<=0 for x in c)
FIRST={b:next((i for i,d in enumerate(DAYS) if L.legs(b,d)),999) for b in FAM}
S0=IX['2026-10-23']
def awake(pool,i): return np.array([FIRST[b]<i or FIRST[b]<=S0 for b in pool])   # known the evening before
def mat(pool): return np.array([[dd((b,),d)[0] for b in pool] for d in DAYS])
# --- day learners: give weights (probability) for day i from rows < i. R: days x books, W: awake days x books
def adahedge(R,Aw):
    n=R.shape[1]; Lc=np.zeros(n); D=0.; P=[]
    for i in range(len(R)):
        a=Aw[i]; eta=np.inf if D<=1e-12 else np.log(max(2,a.sum()))/D; m=Lc[a].min()
        w=np.zeros(n); w[a]=(Lc[a]==m)*1. if eta==np.inf else np.exp(-eta*(Lc[a]-m)); w/=w.sum(); P.append(w)
        l=-R[i]; h=w@l; mm=l[a&(w>0)].min() if eta==np.inf else l[a].min()-np.log((w[a]*np.exp(-eta*(l[a]-l[a].min()))).sum())/eta
        D+=max(0,h-mm); Lc=Lc+np.where(a,l,h)
    return np.array(P)
def fixedshare(R,Aw,alpha=.05,rng=50.):
    n=R.shape[1]; w=np.ones(n)/n; eta=np.sqrt(8*np.log(n)/len(R)); P=[]
    for i in range(len(R)):
        a=Aw[i]; p=np.where(a,w,0); p/=p.sum(); P.append(p); l=(rng-np.clip(R[i],-rng,rng))/(2*rng); h=p@l
        w=w*np.exp(-eta*np.where(a,l,h)); w/=w.sum(); w=(1-alpha)*w+alpha/n
    return np.array(P)
def thompson(R,Aw,rng,draws,s0=15.,k0=1.,a0=1.,k=1):
    """index of the k best sampled books, draws x days x k. Normal-inverse-gamma, prior worth one day"""
    n=R.shape[1]; N=np.zeros(n); S=np.zeros(n); Q=np.zeros(n); out=np.zeros((draws,len(R),k),int)
    for i in range(len(R)):
        kn=k0+N; m=S/kn; an=a0+N/2; bn=a0*s0**2+.5*(Q-kn*m*m); sg=1/rng.gamma(an,1/bn,(draws,n)); x=m+rng.standard_normal((draws,n))*np.sqrt(sg/kn); x[:,~Aw[i]]=-1e9
        out[:,i]=np.argsort(-x,1)[:,:k]; a=Aw[i]; N+=a; S+=np.where(a,R[i],0); Q+=np.where(a,R[i]**2,0)
    return out
def drawP(P,rng,draws,k):   # k books without replacement by weight (Gumbel top-k)
    with np.errstate(divide='ignore'): lp=np.log(P)
    lp=np.where(np.isfinite(lp),lp,-1e6-np.arange(P.shape[1])*0)   # zero-weight books only when nothing else is left
    return np.argsort(-(lp[None]+rng.gumbel(size=(draws,)+P.shape)),2)[:,:,:k]
def score(res,idx):   # res draws x days x 3
    g=res[:,idx,0]; return dict(day=round(g.mean(),2),lose_days=round((np.where(res[:,idx,1]>0,g<=0,False)).sum(1).mean(),1),trades=round(res[:,idx,1].sum(1).mean()),lost=round(res[:,idx,2].sum(1).mean()),p05_95=tuple(np.percentile(g.mean(1),[5,95]).round(1)))
def boot(z,n=4000,s=3):
    z=np.asarray(z); r=np.random.default_rng(s); m=z[r.integers(0,len(z),(n,len(z)))].mean(1); return tuple(np.percentile(m,[5,95]).round(2))
