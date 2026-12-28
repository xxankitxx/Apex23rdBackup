"""Shared pieces: loading the extracted rows, counting table, day ranges."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,glob,math
HM=np.array([1.5,5,10,20]); W="cases/"
MV=["average minute change, 5 min","average minute change, 15 min","average minute change, 30 min","highest less lowest, 5 min","highest less lowest, 15 min","highest less lowest, 30 min"]
def load(kind,part,off=50):
    """kind opt or idx; part 'fit' (before 1 Dec), 'judge' or 'all'. Returns rows and day names."""
    R=[];D=[]
    for p in sorted(glob.glob(W+"2026-*.npz")):
        d=p[-14:-4]
        if (part=="fit" and d>="2026-12-01") or (part=="judge" and d<"2026-12-01"): continue
        a=np.load(p)[kind].astype(float)
        if kind=="opt" and off is not None: a=a[a[:,2]==off]
        R.append(a); D+= [d]*len(a)
    return np.concatenate(R),np.array(D)
OC=dict(s=0,c=1,o=2,k=3,S=4,F=5,P=6,spread=7,exp=8,iv=9,delta=10,gamma=11,theta=12,v30=13,mv=14,mid=20,bid=28,ltp=36)
def surv(x):
    """Share of cases that got at least r away: a counting curve."""
    x=np.sort(x[np.isfinite(x)]); return lambda r: 1-np.searchsorted(x,r,side="left")/len(x)
_W={}
def _w(n,draws=4000,seed=17):
    """How often each of n days is drawn, for every redraw of n whole days."""
    if n not in _W: k=np.random.default_rng(seed).integers(0,n,(draws,n)); _W[n]=np.stack([(k==i).sum(1) for i in range(n)],1).astype(float)
    return _W[n]
def rng_(v): v=np.asarray(v,float); return np.quantile(_w(len(v))@v/len(v),[.025,.975])
def ratio_range(num,den):
    """Range of sum(num)/sum(den) when whole days are drawn again."""
    W=_w(len(num)); return np.quantile((W@np.asarray(num,float))/np.maximum(W@np.asarray(den,float),1e-9),[.025,.975])
