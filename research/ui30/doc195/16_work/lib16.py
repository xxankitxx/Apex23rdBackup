# Visits to levels of NIFTY on one-minute bars. Everything a visit uses is known at the close of the minute before it.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import math,warnings,numpy as np
warnings.simplefilter("ignore",RuntimeWarning)
PDX,PDC,DEX,ORX,SWG,HUN,FIF=1,2,4,8,16,32,64                       # kinds, may be added together; 0 = ordinary price
KIND={PDX:"previous day's high or low",PDC:"previous close",DEX:"today's high or low",ORX:"opening range",SWG:"swings",HUN:"hundreds",FIF:"fifties"}
LIMIT,HOR,TAU=60,45,15.
def load(which="spot",last="2026-10-19"):
    z=np.load(which+".npz"); D=[str(d) for d in z["days"]]; k=[i for i,d in enumerate(D) if d!="2025-10-21" and d<last]
    return [D[i] for i in k],z["bars"][k].astype(float),np.array([360 if "2026-08-03"<=D[i]<"2026-12-07" else 375 for i in k])
def fake(B,n,seed):                                                 # every minute (and every night) turned up or down by a coin
    rng=np.random.default_rng(seed); F=np.empty_like(B); p=q=B[0,0,0]
    for i in range(len(B)):
        s=rng.random(n[i])<.5; pc=np.r_[p,B[i,:n[i]-1,3]]; e=B[i,:n[i]]-pc[:,None]; e[s]=-e[s][:,[0,2,1,3]]
        F[i,:n[i]]=q+np.r_[0,np.cumsum(e[:-1,3])][:,None]+e; F[i,n[i]:]=F[i,n[i]-1,3]; p=B[i,n[i]-1,3]; q=F[i,n[i]-1,3]
    return F
def yard(B,n):                                                      # average five-minute change per quarter of an hour, 20 sessions before
    A=np.full((len(B),25),np.nan)
    for i in range(len(B)):
        a=np.abs(B[i,5:n[i],3]-B[i,:n[i]-5,3]); s=np.arange(5,n[i])//15; A[i,:s[-1]+1]=np.bincount(s,a)/np.bincount(s)
    U=np.full((len(B),375),np.nan)
    for i in range(20,len(B)): U[i]=np.repeat(np.nanmean(A[i-20:i],0),15)
    return U
def following(a):                                                   # for each level and minute, the next minute at which it is true
    m=a.shape[1]; q=np.where(a,np.arange(m,dtype=np.int16),np.int16(m)); return np.minimum.accumulate(q[:,::-1],axis=1)[:,::-1]
class Day:
    def __init__(s,X,h,l,c,u):
        s.X=[float(x) for x in X]; Y=np.asarray(X,float)[:,None]; s.m=len(c); s.h,s.l,s.c,s.u=h.tolist(),l.tolist(),c.tolist(),u[:s.m].tolist()
        s.F,s.L,s.H=following(np.abs(c[None]-Y)>=u[None,:s.m]),following(l[None]<=Y),following(h[None]>=Y)
    def race(s,X,k,side):                                           # from the touch in minute k: 1 held, 0 broke, 2 open or both in one minute
        w=s.u[k]; up,dn=X+w,X-w; h,l=s.h,s.l; e=min(k+LIMIT,s.m-1)
        if side>0:
            if l[k]<=dn: return 0,k
            if s.c[k]>=up: return 1,k
        else:
            if h[k]>=up: return 0,k
            if s.c[k]<=dn: return 1,k
        for q in range(k+1,e+1):
            a,b=h[q]>=up,l[q]<=dn
            if a or b: return (2 if a and b else int(a==(side>0))),q
        return 2,e
    def visits(s,x,b,ttl=None,born=0,only=0,first=False,last=None):
        """All visits to level x, watched from the close of minute b: (minute, side, outcome, minute settled, U). side +1: price came from above."""
        X=s.X[x]; out=[]; i=b; alive=born+ttl if ttl else 10**9; last=s.m-31 if last is None else last
        while i<s.m-1:
            i=int(s.F[x,i])
            if i>=s.m-1: break
            side=1 if s.c[i]>X else -1
            if only and side!=only: break
            k=int((s.L if side>0 else s.H)[x,i+1])
            if k>=s.m or k>alive or k>last: break
            o,r=s.race(X,k,side); out.append((k,side,o,r,s.u[k])); i=r
            if ttl: alive=r+ttl
            if first: break
        return out
    def history(s,X,V,k,side):
        """What is known in minute k about earlier settled visits V on this side: the formula's sums (45 minutes) and the day's counts."""
        H=F=T=0.; Hd=Fd=0; aH=aT=np.nan; rs=[]; other=None; own=-1
        for q,(kq,sq,oq,rq,uq) in enumerate(V):
            if rq>k: break
            if sq!=side:
                if oq<2: other=(rq,oq)
                continue
            age=k-rq; own=rq; aT=age; f=math.exp(-age/TAU) if age<HOR else 0
            if oq==1:
                Hd+=1; aH=age; H+=f
                if f:
                    e=max(min(rq+5,(V[q+1][0] if q+1<len(V) and V[q+1][0]<=k else k)-1),rq); rs.append((((max(s.h[rq:e+1])-X) if side>0 else (X-min(s.l[rq:e+1])))/(uq/2.5),60*(rq-kq)+30.))
            elif oq==0: Fd+=1; F+=f
            else: T+=f
        flip=int(other is not None and other[1]==0 and other[0]>own); m=len(rs); S=np.nan
        if m: S=100*(.2+.25*min(m/3,1)+sum(.35*min(t/6,1)+.2/(1+d/45) for t,d in rs)/m)*math.exp(-aH/TAU)*H/(H+F+.5*T)   # the page's formula, distance 0
        return H,F,T,Hd,Fd,aH,aT,(sum(t for t,_ in rs)/m if m else np.nan),(sum(d for _,d in rs)/m if m else np.nan),S,m,flip
def levels(h,l,c,ph,pl,pc):                                         # (price, watched from the close of minute b, kind, minute it was made, forming side)
    m=len(c); L=[(ph,0,PDX,-1,0),(pl,0,PDX,-1,0),(pc,0,PDC,-1,0),(h[:15].max(),14,ORX,14,0),(l[:15].min(),14,ORX,14,0)]
    for x in range(int(math.floor(l.min()/50)),int(math.ceil(h.max()/50))+1): L.append((x*50.,0,HUN if x%2==0 else FIF,-1,0))
    a,b=h[2:m-2],l[2:m-2]
    for j in (2+np.flatnonzero((a>h[:m-4])&(a>h[1:m-3])&(a>h[3:m-1])&(a>h[4:m]))).tolist(): L.append((h[j],j+4,SWG,j,-1))
    for j in (2+np.flatnonzero((b<l[:m-4])&(b<l[1:m-3])&(b<l[3:m-1])&(b<l[4:m]))).tolist(): L.append((l[j],j+4,SWG,j,1))
    rh,rl=np.maximum.accumulate(h),np.minimum.accumulate(l)
    for j in np.flatnonzero((np.r_[True,h[1:]>rh[:-1]])[:m-5]&(rh[4:m-1]==h[:m-5])).tolist(): L.append((h[j],j+4,DEX,j,-1))
    for j in np.flatnonzero((np.r_[True,l[1:]<rl[:-1]])[:m-5]&(rl[4:m-1]==l[:m-5])).tolist(): L.append((l[j],j+4,DEX,j,1))
    return L
