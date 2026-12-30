import sys; sys.path.insert(0,'D:/ApexOptions/research/sweet50/agent_learn')
from learn_base import *
from collections import defaultdict
def sg(x): return 1 if x=="CE" else -1
class Pol:
    feat=False; need=3
    def __init__(p): p.B=Brain(p.feat); p.init()
    def init(p): pass
    def day(p,s): pass
    def __call__(p,s):
        p.B.see(s)
        if p.B.new: p.ready=len(p.B.H)>=p.need; p.day(s)
        return p.go(s)
    def go(p,s): return pick(s,PAIR)
def stack(H):
    """lessons: one averaged row per three minutes and side; plus the pair's own trades marked"""
    X=[];r=[];w=[];u=[]
    for k,d in enumerate(H):
        m=np.isin(d.book,PAIR); X+=[d.C[0],d.X[m]]; r+=[d.C[1],np.clip(d.r[m],-15,25)]; n=len(d.C[1])+m.sum(); w.append(np.full(n,k)); u+=[np.zeros(len(d.C[1]),bool),np.ones(m.sum(),bool)]
    return np.vstack(X),np.concatenate(r),np.concatenate(w),np.concatenate(u)
class Gate(Pol):
    """pair trades, vetoed when a model fitted on all past trades of all books scores them below the q-quantile of its past pair scores"""
    feat=True; q=.3
    def day(p,s):
        p.m=None
        if p.ready:
            X,r,w,bk=stack(p.B.H); mu,sd=X.mean(0),X.std(0)+1e-9; p.sc=lambda Z:np.clip((Z-mu)/sd,-4,4); Z=p.sc(X)
            p.m=p.fit(Z,r,w,bk); u=bk; p.th=np.quantile(p.m(Z[u]),p.q) if u.sum()>5 else -9e9
    def go(p,s):
        a=pick(s,PAIR)
        if a is None or p.m is None: return a
        z=p.m(p.sc(p.B.now(s,[s.sigs[a[0]]])))[0]
        return a if z>=p.th else None
def irls(Z,y,l=50.,it=6,sw=None):
    A=np.c_[Z,np.ones(len(Z))]; b=np.zeros(A.shape[1]); sw=np.ones(len(y)) if sw is None else sw
    for _ in range(it):
        q=1/(1+np.exp(-A@b)); W=sw*q*(1-q)+1e-6; b+=np.linalg.solve((A*W[:,None]).T@A+l*np.eye(len(b)),A.T@(sw*(y-q))-l*b)
    return b
class Logit(Gate):
    def fit(p,Z,r,w,bk): b=irls(Z,r>0); return lambda Q:Q@b[:-1]+b[-1]
class LogitFade(Gate):
    def fit(p,Z,r,w,bk): b=irls(Z,r>0,sw=.8**(w.max()-w)); return lambda Q:Q@b[:-1]+b[-1]
class Ridge(Gate):
    def fit(p,Z,r,w,bk): y=np.clip(r,-15,25); b=np.linalg.solve(Z.T@Z+200*np.eye(NF),Z.T@(y-y.mean())); return lambda Q:Q@b
class KNN(Gate):
    def fit(p,Z,r,w,bk):
        def f(Q): D=((Q[:,None]-Z[None])**2).sum(2); j=np.argpartition(D,40,1)[:,:40]; return r[j].mean(1)
        return f
class NB(Gate):
    def fit(p,Z,r,w,bk):
        E=np.quantile(Z,[.25,.5,.75],axis=0); y=r>0; L=np.zeros((NF,4))
        for c in range(NF):
            b=np.searchsorted(E[:,c],Z[:,c])
            for v in range(4): L[c,v]=np.log((y[b==v].sum()+10)/(y.sum()+40)/(((~y)[b==v].sum()+10)/((~y).sum()+40)))
        return lambda Q:sum(L[c,np.searchsorted(E[:,c],Q[:,c])] for c in range(NF))
class Tree(Gate):
    def fit(p,Z,r,w,bk):
        def grow(ix,dep):
            if dep==0 or len(ix)<200: return r[ix].mean()
            best=(0,)
            for c in range(NF):
                for t in np.quantile(Z[ix,c],[.2,.4,.6,.8]):
                    a=Z[ix,c]<=t; n=a.sum()
                    if n<80 or len(ix)-n<80: continue
                    g=(r[ix][a].mean()-r[ix][~a].mean())**2*n*(len(ix)-n)/len(ix)
                    if g>best[0]: best=(g,c,t,a)
            if len(best)<2: return r[ix].mean()
            return best[1],best[2],grow(ix[best[3]],dep-1),grow(ix[~best[3]],dep-1)
        T=grow(np.arange(len(r)),3)
        def f1(z,T):
            while isinstance(T,tuple): T=T[2] if z[T[0]]<=T[1] else T[3]
            return T
        return lambda Q:np.array([f1(z,T) for z in Q])
# ---- choosing books
def daysum(p,b): return [100*(np.prod([1+x/100 for x in h[2][b]])-1) for h in p if b in h[2]]
class Chooser(Pol):
    """pair first, plus one learned guest book"""
    keep=PAIR; n=1
    def day(p,s):
        p.g=[]
        if p.ready:
            st={b for h in s.past for b in h[2]}; v=[]
            for b in st:
                x=[r for h in s.past for r in h[2].get(b,[])]; 
                if len(x)>=12 and b not in PAIR: v.append((p.val(s,b,np.array(x)),b))
            p.g=[b for z,b in sorted(v,reverse=True)[:p.n] if z>0]
    def go(p,s): return pick(s,tuple(p.keep)+tuple(p.g))
class UCB(Chooser):
    def val(p,s,b,x): return x.mean()+x.std()*np.sqrt(np.log(1+len(s.past))/len(x))
class LCB(Chooser):
    def val(p,s,b,x): return x.mean()-x.std()/np.sqrt(len(x))
class Thompson(Chooser):
    def init(p): p.R=np.random.default_rng(7)
    def val(p,s,b,x): return p.R.normal(x.mean()*len(x)/(len(x)+20),x.std()/np.sqrt(len(x)))
class Kelly(Chooser):
    def val(p,s,b,x): return np.log1p(np.clip(x,-90,None)/100).mean()
class CapDay(Chooser):
    """the bench's own idea of a good day"""
    def val(p,s,b,x): d=np.array(daysum(s.past,b)); return np.minimum(d,30).mean()/100-.05*(d<0).mean()
class Recent(Chooser):
    def val(p,s,b,x): d=daysum(s.past,b); w=.75**np.arange(len(d))[::-1]; return (np.clip(d,-30,30)*w).sum()/w.sum()
class SoloCap(CapDay): keep=(); n=2
class SoloLCB(LCB): keep=(); n=2
class SoloKelly(Kelly): keep=(); n=2
M=[Logit,LogitFade,Ridge,KNN,NB,Tree,UCB,LCB,Thompson,Kelly,CapDay,Recent,SoloCap,SoloLCB,SoloKelly]
MECHS=[dict(name=c.__name__,how="",make=c) for c in M]
