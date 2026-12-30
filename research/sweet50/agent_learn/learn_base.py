import os
for _k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ.setdefault(_k,'1')   # workers started later use one core each
import numpy as np
PAIR=("apex_edge","spot_orb45")
_XC={}
class Day: __slots__=("day","facts","T","book","rr","i","o","r","X","spot","strad","by","F","C")
NF=16
FN="mv5 mv15 mv30 daymv pos range er30 strad15 stradday minute same opp crowdr samer oppr bookday".split()
def _path(spot,strad,k):
    """index and straddle readings from the first k complete minutes, for a buyer of calls; the caller flips the sided ones"""
    v=np.zeros(9); al=spot[:k]
    if k<2 or not np.isfinite(al[-1]): return v
    sp=al[-31:]; z=al[-1]
    for c,w in ((0,5),(1,15),(2,30)):
        a=sp[-1-min(w,len(sp)-1)]; v[c]=(z-a)/z*1e4 if a==a else 0
    g=al[np.isfinite(al)]; hi=g.max(); lo=g.min(); v[3]=(z-g[0])/z*1e4; v[4]=(z-lo)/(hi-lo+1e-9)-.5; v[5]=(hi-lo)/z*1e4
    dd=np.abs(np.diff(sp)); dd=dd[dd==dd].sum(); v[6]=abs(sp[-1]-sp[0])/dd if dd>0 and sp[0]==sp[0] else 0
    g=strad[:k]; g=g[np.isfinite(g)]
    if len(g)>16: v[7]=100*(g[-1]/g[-16]-1)
    if len(g)>1: v[8]=100*(g[-1]/g[0]-1)
    return v
def feats(B,Br,I,dbook,dr,di,do,dres,spot,strad):
    """readings known at the second of each signal; sided (+ = with the trade)"""
    n=len(I); X=np.zeros((n,NF)); m=np.minimum(I//60,len(spot)); tab={k:_path(spot,strad,int(k)) for k in set(m.tolist())}
    X[:,:9]=np.array([tab[k] for k in m.tolist()]); X[:,:5]*=Br[:,None]; X[:,9]=I/60
    if len(di):
        t=I[:,None]; a=(di<t)&(di>t-900); s=dr==Br[:,None]; f=(do<=t)&(do>t-3600)
        X[:,10]=(a&s).sum(1); X[:,11]=(a&~s).sum(1); d4=dres.astype('f4'); mn=lambda u:(u.astype('f4')@d4)/(u.sum(1)+5)
        X[:,12]=mn(f); X[:,13]=mn(f&s); X[:,14]=mn(f&~s)
        c={b:j for j,b in enumerate(dict.fromkeys(dbook.tolist()))}; db=np.array([c[b] for b in dbook.tolist()]); qb=np.array([c.get(b,-1) for b in B.tolist()])
        X[:,15]=mn((do<=t)&(db==qb[:,None]))
    return np.nan_to_num(X)
class Brain:
    """remembers everything it has been shown; builds finished days for training"""
    def __init__(b,feat=False): b.H=[]; b.day=None; b.feat=feat; b.ops={}; b.f={}; b.new=False
    def see(b,s):
        b.new=False
        if b.day!=s.day:
            if b.day is not None: b._close(s.past[-1])
            b.day=s.day; b.ops={}; b.f={}; b.new=True; b.facts=s.facts
        for x in s.sigs: b.ops[(x.book,s.t)]=x.rr; b.f[(x.book,s.t)]=x.f
        b.last=s; return b
    def _close(b,past):
        d=Day(); d.day,d.facts=b.day,b.facts; s=b.last; done,live,d.spot,d.strad=s.done,s.live,s.spot,s.straddle; O={}; 
        for x in done: b.ops[(x.book,x.i)]=x.rr; O[(x.book,x.i)]=(x.o,x.r)
        for x in live: b.ops[(x.book,x.i)]=x.rr
        R=past[2]; T=[]; c={}
        for (bk,i),rr in sorted(b.ops.items(),key=lambda z:z[0][1]):
            k=c.get(bk,0); c[bk]=k+1; l=R.get(bk,[])
            if (bk,i) in O: o,r=O[(bk,i)]
            elif k<len(l): o,r=min(i+1200,22200),l[k]
            else: continue
            T.append((bk,rr,i,o,r))
        d.T=T; d.book=np.array([x[0] for x in T]); d.rr=np.array([1 if x[1]=="CE" else -1 for x in T]); d.i=np.array([x[2] for x in T]); d.o=np.array([x[3] for x in T]); d.r=np.array([x[4] for x in T]); d.F=dict(b.f)
        d.by=R; d.X=None
        if b.feat and T:
            q,X=_XC.get(d.day,((),None))                                         # same day, same trades, same readings: compute once a process
            if len(q)<len(T) or q[len(T)-1][:3]!=T[-1][:3]: X=feats(d.book,d.rr,d.i,d.book,d.rr,d.i,d.o,d.r,d.spot,d.strad); _XC[d.day]=(T,X)
            d.X=X[:len(T)]
            # near-copies that buy the same side within three minutes are one lesson, not twenty: average them
            _,g=np.unique(d.i//180*2+(d.rr>0),return_inverse=True); n=np.bincount(g); r=np.clip(d.r,-15,25)
            d.C=(np.array([np.bincount(g,d.X[:,c])/n for c in range(NF)]).T,np.bincount(g,r)/n)
        b.H.append(d)
    def now(b,s,xs):
        dn=s.done; lv=[x for x in s.live]
        bk=np.array([x.book for x in dn]+[x.book for x in lv]); rr=np.array([1 if x.rr=="CE" else -1 for x in dn]+[1 if x.rr=="CE" else -1 for x in lv]); i=np.array([x.i for x in dn]+[x.i for x in lv]); o=np.array([x.o for x in dn]+[99999]*len(lv)); r=np.array([x.r for x in dn]+[0.]*len(lv))
        return feats(np.array([x.book for x in xs]),np.array([1 if x.rr=="CE" else -1 for x in xs]),np.array([s.t]*len(xs)),bk,rr,i,o,r,s.spot,s.straddle)
def pick(s,books,ex="own"):
    for b in books:
        for k,x in enumerate(s.sigs):
            if x.book==b: return k,ex
