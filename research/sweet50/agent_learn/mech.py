"""Fifty learning ways to run the live panel. Every one starts as the live pair and learns only from what the bench has shown it:
past sessions, today's finished paper trades, the index path. Built by build.py from the working parts b1..b7."""
import os
for _k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ.setdefault(_k,'1')
import numpy as np
PAIR=("apex_edge","spot_orb45")
_XC={}
class Day: __slots__=("day","facts","T","book","rr","i","o","r","X","spot","strad","by","F","C")
NF=16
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
class LCB(Chooser):
    def val(p,s,b,x): return x.mean()-x.std()/np.sqrt(len(x))
class Thompson(Chooser):
    def init(p): p.R=np.random.default_rng(7)
    def val(p,s,b,x): return p.R.normal(x.mean()*len(x)/(len(x)+20),x.std()/np.sqrt(len(x)))
def sim(d,ok,stop=None):
    """walk a finished day for a panel; ok(k)->bool on trade index; returns list of results"""
    free=-1; m=[]; cap=1.
    for k in range(len(d.i)):
        if d.i[k]<=free or not ok(k): continue
        if stop and stop(m,100*(cap-1),d.i[k]/60): break
        m.append(d.r[k]); cap*=1+d.r[k]/100; free=d.o[k]
    return m,100*(cap-1)
def cs(x): return min(x,30)/100-.05*(x<0)
class LearnStop(Pol):
    """choose the day-stop that would have served the pair best so far"""
    R=[None]+[(lambda m,x,t,a=a:x>=a) for a in (10,15,20,30)]+[(lambda m,x,t,a=a:x<=-a) for a in (8,15,20)]+[(lambda m,x,t,a=a:len(m)>=a) for a in (1,2,3,4)]+[(lambda m,x,t,a=a:t>=a) for a in (60,120,180,240)]
    def init(p): p.w=np.zeros(len(p.R)); p.w[0]=.1; p.c=None
    def day(p,s):
        if p.B.H:
            d=p.B.H[-1]; u=np.isin(d.book,PAIR)
            for j,e in enumerate(p.R): p.w[j]+=cs(sim(d,lambda k:u[k],e)[1])
            p.c=p.R[int(p.w.argmax())]
    def go(p,s):
        if p.c and p.c([x.r for x in s.mine],s.pnl,s.min): return None
        return pick(s,PAIR)
class Table(Pol):
    """refuse a pair trade when its cell of past pair trades has a negative shrunk average"""
    pr=4; prior=3.
    def day(p,s):
        p.t=defaultdict(list)
        for d in p.B.H:
            u=[k for k in range(len(d.i)) if d.book[k] in PAIR]; seen=[]
            for k in u: p.t[p.cell(d.book[k],d.rr[k],d.i[k],[(d.book[j],d.rr[j],d.r[j]) for j in seen if d.o[j]<=d.i[k]],d.facts)].append(d.r[k]); seen.append(k)
    def go(p,s):
        a=pick(s,PAIR)
        if a:
            x=s.sigs[a[0]]; v=p.t[p.cell(x.book,sg(x.rr),s.t,[(y.book,sg(y.rr),y.r) for y in s.done if y.book in PAIR],s.facts)]
            if (sum(v)+p.pr*p.prior)/(len(v)+p.pr)<0: return None
        return a
class Markov(Table):
    def cell(p,b,rr,i,prev,f): return (b,None if not prev else prev[-1][2]>0,None if not prev else prev[-1][1]==rr)
class KthTrade(Table):
    def cell(p,b,rr,i,prev,f): return min(len(prev),4)
class HourTab(Table):
    def cell(p,b,rr,i,prev,f): return (b,min(i//2700,6))
class DayKind(Table):
    def cell(p,b,rr,i,prev,f): return (b,f["expiry"],f["eve"],rr*np.sign(f["gap"] or 0))
def skill(past,n=20,cl=20):
    R=defaultdict(list)
    for h in past:
        for b,v in h[2].items(): R[b]+=v
    return {b:np.clip(v,-cl,cl).sum()/(len(v)+n) for b,v in R.items()}
class BadCrowd(Pol):
    mg=2; bl=-.3
    """contrarian: many proven losers on the same side = leave it"""
    def day(p,s): k=skill(s.past); p.bad={b for b in k if k[b]<p.bl}
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.ready:
            r=s.sigs[a[0]].rr; S={x.book for x in s.recent if x.rr==r and x.book in p.bad}; O={x.book for x in s.recent if x.rr!=r and x.book in p.bad}
            if len(S)>len(O)+p.mg: return None
        return a
class GoodLive(Pol):
    """expert vote: open trades of books with a positive past, weighted; go with the vote only"""
    def day(p,s): p.k=skill(s.past)
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.ready:
            r=sg(s.sigs[a[0]].rr); v=sum(sg(x.rr)*r*max(p.k.get(x.book,0),0) for x in s.live)
            if v<0: return None
        return a
class Elo(Pol):
    top=25
    """books that entered within the same 20 minutes play a match; higher result wins rating; the rating-weighted live side must not oppose"""
    def init(p): p.e=defaultdict(float)
    def day(p,s):
        if not p.B.H: return
        d=p.B.H[-1]; w=d.i//1200
        for q in np.unique(w):
            ix=np.where(w==q)[0]; res={}
            for k in ix: res.setdefault(d.book[k],[]).append(d.r[k])
            b=sorted(res); v=np.array([np.mean(res[x]) for x in b]); R=np.array([p.e[x] for x in b])
            if len(b)<2: continue
            S=(np.sign(v[:,None]-v)+1)/2; E=1/(1+10**((R-R[:,None])/400)); g=(S-E).sum(1)/len(b)*16
            for x,z in zip(b,g): p.e[x]+=z
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.ready:
            r=sg(s.sigs[a[0]].rr); top=sorted(p.e,key=lambda b:-p.e[b])[:p.top]; v=[sg(x.rr)*r for x in s.live if x.book in top]
            if sum(v)<0: return None
        return a
class Friends(Pol):
    """for each other book learn how pair trades did when it had signalled the same side / other side in the last 15 minutes; add the lifts"""
    def day(p,s):
        p.L={}; A=defaultdict(list); al=[]
        for d in p.B.H:
            for k in range(len(d.i)):
                if d.book[k] in PAIR:
                    r=np.clip(d.r[k],-12,20); al.append(r); m=(d.i<d.i[k])&(d.i>d.i[k]-900)
                    for key in set(zip(d.book[m].tolist(),(d.rr[m]==d.rr[k]).tolist())): A[key].append(r)
        if len(al)>15: g=np.mean(al); p.L={k:(np.sum(v)-len(v)*g)/(len(v)+15) for k,v in A.items() if len(v)>4}
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.L:
            r=s.sigs[a[0]].rr; K={(x.book,x.rr==r) for x in s.recent}; v=[p.L[k] for k in K if k in p.L]
            if len(v)>3 and np.mean(v)<-.3: return None
        return a
class Cusum(Pol):
    """each pair book is benched while its running drawdown (in trades, half a per cent a trade allowed) is deeper than 25 points; it comes back when paper trades mend it"""
    def day(p,s): pass
    def go(p,s):
        ok=[]
        for b in PAIR:
            c=0
            for r in [r for h in s.past for r in h[2].get(b,[])]+[x.r for x in s.done if x.book==b]: c=min(0,c+r-.5)
            if c>-25: ok.append(b)
        return pick(s,ok)
class Kalman(Pol):
    """each book's true average drifts; a Kalman filter tracks it; pair books trade while >0, best guest only if its lower bound >0"""
    def day(p,s):
        p.g=[];p.pp=[]
        for b in sorted({b for h in s.past for b in h[2]}|set(PAIR)):
            m,v=(2.,4.) if b in PAIR else (0.,4.)
            for h in s.past:
                v+=.3
                for r in h[2].get(b,[]): k=v/(v+144); m+=k*(np.clip(r,-30,30)-m); v*=1-k
            if b in PAIR: 
                if m>0: p.pp.append(b)
            elif m-np.sqrt(v)>0: p.g.append((m-np.sqrt(v),b))
        p.g=[b for z,b in sorted(p.g,reverse=True)[:1]]
    def go(p,s): return pick(s,p.pp+p.g)
class HMM(Pol):
    """today's tape is 'working' or 'not working'; every finished paper trade moves the belief; stand aside when 'not working' is likely"""
    def go(p,s):
        a=pick(s,PAIR)
        if a and s.done:
            lo=0.; seen={}
            for x in s.done:
                if x.o>s.t-7200:
                    k=(x.rr,x.i//300,x.r>0)                   # clones trading together count once
                    if k in seen: continue
                    seen[k]=1; lo=.95*lo+(np.log(.55/.40) if x.r>0 else np.log(.45/.60))
            if lo<-1.: return None
        return a
class SideHedge(Pol):
    """expert weights over the two sides within the day: side weights fall with losing paper trades"""
    def go(p,s):
        a=pick(s,PAIR)
        if a:
            w={"CE":0.,"PE":0.}
            for x in s.done: w[x.rr]+=np.clip(x.r,-15,15)*.5**((s.t-x.o)/3600)/15
            r=s.sigs[a[0]].rr; o="PE" if r=="CE" else "CE"
            if w[r]<w[o]-3: return None
        return a
class Hedger(Pol):
    """learn the book that wins on the days the pair loses; it may trade only while the account is down today"""
    def day(p,s):
        p.g=[]
        P=[100*(np.prod([1+r/100 for b in PAIR for r in h[2].get(b,[])])-1) for h in s.past]; v=[]
        for b in sorted({b for h in s.past for b in h[2]}):
            if b in PAIR: continue
            x=[np.clip(np.sum(h[2][b]),-30,30) for h,q in zip(s.past,P) if q<0 and b in h[2]]
            if len(x)>=3: v.append((np.sum(x)/(len(x)+3),b))
        p.g=[b for z,b in sorted(v,reverse=True)[:1] if z>0]
    def go(p,s): return pick(s,PAIR+tuple(p.g if s.pnl<0 else ()))
class ExitBandit(Pol):
    """each trade also teaches which exit; pull the exit with the best optimistic average of the account's own trades"""
    A=("own","stop -10","sell +15","sell +20, stop -10")
    def init(p): p.h={e:[2.] for e in p.A}; p.m=[]
    def day(p,s): 
        for x in p.m: p.h[x.exit].append(x.r)
        p.m=[]
    def go(p,s):
        p.m=s.mine; a=pick(s,PAIR)
        if a: n=sum(map(len,p.h.values())); return a[0],max(p.A,key=lambda e:np.mean(p.h[e])+3*np.sqrt(np.log(n+1)/len(p.h[e])))
class MLP(Gate):
    def fit(p,Z,r,w,bk):
        R=np.random.default_rng(3); W=R.normal(0,.3,(NF,6)); c=np.zeros(6); v=R.normal(0,.3,6); y=(r>0).astype(float); y=y-y.mean()
        for _ in range(120):
            h=np.tanh(Z@W+c); e=(h@v-y)/len(y); gv=h.T@e+1e-3*v; g=e[:,None]*v*(1-h*h); W-=1.*(Z.T@g+1e-3*W); c-=1.*g.sum(0); v-=1.*gv
        return lambda Q:np.tanh(Q@W+c)@v
class Boost(Gate):
    def fit(p,Z,r,w,bk):
        E=np.quantile(Z,[.2,.4,.6,.8],axis=0); B=[(Z[:,c]>E[j,c]) for c in range(NF) for j in range(4)]; I=[(c,E[j,c]) for c in range(NF) for j in range(4)]; B=np.array(B,'f4'); y=np.clip(r,-15,20).astype('f4'); y-=y.mean(); n1=B.sum(1)+50; n0=(1-B).sum(1)+50; H=[]
        for _ in range(25):
            s1=B@y; s0=y.sum()-s1; g=s1**2/n1+s0**2/n0; j=int(g.argmax()); u,v=.3*s1[j]/n1[j],.3*s0[j]/n0[j]; y-=np.where(B[j]>0,u,v); H.append((I[j],u,v))
        return lambda Q:sum(np.where(Q[:,c]>t,u,v) for (c,t),u,v in H)
class BigLoss(Gate):
    """predicts only the chance of a full stop"""
    def fit(p,Z,r,w,bk): b=irls(Z,r<-8); return lambda Q:-(Q@b[:-1])
class Novel(Gate):
    """refuse what looks least like anything seen before"""
    q=.2
    def fit(p,Z,r,w,bk): S=np.linalg.inv(np.cov(Z.T)+.05*np.eye(NF)); return lambda Q:-((Q@S)*Q).sum(1)
class Forest(Gate):
    def fit(p,Z,r,w,bk):
        R=np.random.default_rng(5); y=np.clip(r,-15,20); T=[]
        for _ in range(40):                                   # random ferns: three random cuts, eight boxes
            c=R.integers(0,NF,3); t=np.array([R.choice(Z[:,k]) for k in c]); k=((Z[:,c]>t)*[1,2,4]).sum(1); n=np.bincount(k,minlength=8); T.append((c,t,(np.bincount(k,y,minlength=8)+60*y.mean())/(n+60)))
        return lambda Q:sum(v[((Q[:,c]>t)*[1,2,4]).sum(1)] for c,t,v in T)
FK="rv15_spot vix er60 range_vs_norm spread_pct agree_same agree_other vwap_side_with breadth_dir mv300 day_move".split()
def fvec(f,rr):
    v=[f.get(k) for k in FK]; v=[np.nan if x is None else float(x) for x in v]
    for j in (8,9,10): v[j]*=rr
    return v
class SignalFacts(Pol):
    """logistic on the engine's own facts printed with each signal"""
    def init(p): p.X=[];p.y=[];p.pr=[]
    def day(p,s):
        p.b=None
        if not p.B.H: return
        d=p.B.H[-1]
        for k in range(len(d.i)):
            f=d.F.get((d.book[k],d.i[k]))
            if f: p.X.append(fvec(f,d.rr[k])); p.y.append(d.r[k]>0); p.pr.append(d.book[k] in PAIR)
        if p.ready:
            X=np.array(p.X); p.mu=np.nanmean(X,0); p.sd=np.nanstd(X,0)+1e-9; Z=np.clip(np.nan_to_num((X-p.mu)/p.sd),-4,4); p.b=irls(Z,np.array(p.y)); z=(Z@p.b[:-1])[np.array(p.pr)]; p.th=np.quantile(z,.3) if len(z)>5 else -9
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.b is not None:
            x=s.sigs[a[0]]; z=np.clip(np.nan_to_num((np.array(fvec(x.f,sg(x.rr)))-p.mu)/p.sd),-4,4)@p.b[:-1]
            if z<p.th: return None
        return a
class OpenLogit(Gate):
    """any book may trade: a signal scoring in the top 1 % of everything seen so far, pair otherwise"""
    top=.99
    def fit(p,Z,r,w,bk): b=irls(Z,r>0); f=lambda Q:Q@b[:-1]; p.hi=np.quantile(f(Z),p.top); return f
    def day(p,s): p.k=skill(s.past); Gate.day(p,s)
    def go(p,s):
        a=pick(s,PAIR)
        if a or p.m is None: return a
        j=[k for k,x in enumerate(s.sigs) if p.k.get(x.book,0)>.5]
        if not j: return None
        z=p.m(p.sc(p.B.now(s,[s.sigs[k] for k in j]))); k=int(z.argmax()); return (j[k],"own") if z[k]>=p.hi else None
class SimilarDays(Pol):
    """compare the first part of today's index path with past days at the same minute; the pair trades unless its average on the five nearest days is negative"""
    def go(p,s):
        a=pick(s,PAIR)
        if a and len(p.B.H)>=6 and s.min>=10:
            def v(sp,st,f): x=_path(sp,st,min(s.min,len(sp))); return np.array([abs(x[3])/40,x[5]/50,x[6],x[8]/10,abs(f["gap"] or 0)/150])
            q=v(s.spot,s.straddle,s.facts); D=[]
            for d in p.B.H:
                u=np.isin(d.book,PAIR); D.append((np.abs(v(d.spot,d.strad,d.facts)-q).sum(),d.day,np.clip(d.r[u&(d.i>s.t-1800)],-12,20).tolist()))
            r=sum([x[2] for x in sorted(D)[:5]],[])
            if r and np.mean(r)<0: return None
        return a
class Pause(Pol):
    """learn how long to rest after a loss: the pause (0,15,30,60,90 min or the day) that served the pair best on all past days"""
    A=(0,15,30,60,90,400)
    def init(p): p.w=np.zeros(6); p.w[0]=.1; p.c=0
    def day(p,s):
        if p.B.H:
            d=p.B.H[-1]; u=np.where(np.isin(d.book,PAIR))[0]
            for j,A in enumerate(p.A):
                free=-1; cap=1
                for k in u:
                    if d.i[k]<=free: continue
                    cap*=1+d.r[k]/100; free=d.o[k]+(60*A if d.r[k]<=0 else 0)
                p.w[j]+=cs(100*(cap-1))
            p.c=p.A[int(p.w.argmax())]
    def go(p,s):
        if s.mine and s.mine[-1].r<=0 and s.t-s.mine[-1].o<60*p.c: return None
        return pick(s,PAIR)
class Breadth(Pol):
    """learned line: result of a pair trade against the share of paper trades won so far today; skip when the line says below zero"""
    def x(p,rs): return (sum(r>0 for r in rs)+10)/(len(rs)+22)
    def day(p,s):
        P=[]
        for d in p.B.H:
            for k in np.where(np.isin(d.book,PAIR))[0]: P.append((p.x(d.r[d.o<=d.i[k]]),np.clip(d.r[k],-12,20)))
        p.l=None
        if len(P)>=12: x,y=np.array(P).T; b=((x-x.mean())*(y-y.mean())).sum()/(((x-x.mean())**2).sum()+.05); p.l=(y.mean()-b*x.mean(),b)
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.l and p.l[0]+p.l[1]*p.x([x.r for x in s.done])<0: return None
        return a
def means(past,n=20):
    R=defaultdict(list)
    for h in past:
        for b,v in h[2].items(): R[b]+=list(np.clip(v,-20,25))
    return R
class CrowdLine(Pol):
    """line of pair results against how many books had just bought the same side"""
    def day(p,s):
        P=[]; p.l=None
        for d in p.B.H:
            for k in np.where(np.isin(d.book,PAIR))[0]: m=(d.i<d.i[k])&(d.i>d.i[k]-900)&(d.rr==d.rr[k]); P.append((np.sqrt(len(set(d.book[m]))),np.clip(d.r[k],-12,20)))
        if len(P)>=12: x,y=np.array(P).T; b=((x-x.mean())*(y-y.mean())).sum()/(((x-x.mean())**2).sum()+10); p.l=(y.mean()-b*x.mean(),b)
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.l:
            r=s.sigs[a[0]].rr
            if p.l[0]+p.l[1]*np.sqrt(len({x.book for x in s.recent if x.rr==r}))<0: return None
        return a
class QTable(Pol):
    """reinforcement learning on the pair's replayed days: state = day so far x trades done; skip when going on from this state has cost money"""
    def st(p,x,n): return (int(np.digitize(x,(-8,0,10,25))),min(n,3))
    def init(p): p.V=defaultdict(list)
    def day(p,s):
        if p.B.H:
            d=p.B.H[-1]; free=-1; cap=1; tr=[]
            for k in np.where(np.isin(d.book,PAIR))[0]:
                if d.i[k]>free: tr.append((100*(cap-1),d.r[k])); cap*=1+d.r[k]/100; free=d.o[k]
            end=100*(cap-1)
            for n,(x,r) in enumerate(tr): p.V[p.st(x,n)].append(100*(cs(end)-cs(x)))
    def go(p,s):
        a=pick(s,PAIR)
        if a: v=p.V[p.st(s.pnl,len(s.mine))]; return None if (sum(v)+3*4)/(len(v)+3)<0 else a
class PeakStop(Pol):
    qq=.5; fl=8
    """stop for the day once today's profit is above the middle of the pair's past best points of the day"""
    def init(p): p.P=[]
    def day(p,s):
        if p.B.H:
            d=p.B.H[-1]; free=-1; cap=1; hi=0
            for k in np.where(np.isin(d.book,PAIR))[0]:
                if d.i[k]>free: cap*=1+d.r[k]/100; free=d.o[k]; hi=max(hi,100*(cap-1))
            p.P.append(hi)
    def go(p,s): return None if len(p.P)>=5 and s.pnl>=max(p.fl,np.quantile(p.P,p.qq)) else pick(s,PAIR)
class OneRule(Pol):
    """the single yes/no fact that has split the pair's own record most widely (8+ trades on each side); its losing side is refused if below zero"""
    feat=True
    def day(p,s):
        p.c=None
        if not p.B.H: return
        U=[np.isin(d.book,PAIR) for d in p.B.H]; X=np.vstack([d.X[u] for d,u in zip(p.B.H,U)]); r=np.clip(np.concatenate([d.r[u] for d,u in zip(p.B.H,U)]),-12,20); best=2.
        if len(r)<20: return
        for c in range(NF):
            for q in (.33,.5,.67):
                t=np.quantile(X[:,c],q); a=X[:,c]>t; n=a.sum()
                if n<8 or len(r)-n<8: continue
                z=(r[a].mean()-r[~a].mean())/(r.std()*np.sqrt(1/n+1/(len(r)-n)))
                if abs(z)>best and min(r[a].mean(),r[~a].mean())<0: best=abs(z); p.c=(c,t,z>0)
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.c and (p.B.now(s,[s.sigs[a[0]]])[0,p.c[0]]>p.c[1])!=p.c[2]: return None
        return a
class DayMarkov(Pol):
    """yesterday's paper result of each pair book (won/lost) decides if it plays today, by its own past habit"""
    def day(p,s):
        p.ok=[]
        for b in PAIR:
            v=[np.sum(h[2][b]) for h in s.past if b in h[2]]; nx=[np.clip(y,-30,30) for x,y in zip(v,v[1:]) if v and (x>0)==(v[-1]>0)]
            if (sum(nx)+12)/(len(nx)+3)>=0: p.ok.append(b)
    def go(p,s): return pick(s,p.ok)
class FamilyBayes(Pol):
    """a book's average is pulled to its family's average; the best such book may take ONE trade a day, only while the pair has not traded yet or is down"""
    def day(p,s):
        R=means(s.past); F=defaultdict(list); fam=lambda b:b.split("_")[0][:3]
        for b,x in R.items(): F[fam(b)]+=[np.mean(x)]*(len(x)>5)
        v=[((np.sum(x)+40*np.sum(F[fam(b)])/(len(F[fam(b)])+3))/(len(x)+40),b) for b,x in R.items() if b not in PAIR and len(x)>5]; p.g=(max(v)[1],) if v and len(s.past)>=5 and max(v)[0]>0 else ()
    def go(p,s):
        a=pick(s,PAIR)
        if a: return a
        if s.pnl<=0 and not any(x.book in p.g for x in s.mine): return pick(s,p.g)
class LateGuest(LCB):
    """the guest only fills silence: when the account has made no trade in the first two hours"""
    n=1
    def go(p,s): return pick(s,PAIR+(tuple(p.g) if s.min>=120 and not s.mine else ()))
class HourGuest(Pol):
    """for each hour the book with the best past average in that hour (shrunk) is guest, if above +3 %"""
    def day(p,s):
        T=defaultdict(list)
        for d in p.B.H:
            for b,i,r in zip(d.book.tolist(),d.i.tolist(),d.r.tolist()): T[(b,i//3600)].append(np.clip(r,-15,20))
        p.g={}
        for (b,h),v in sorted(T.items()):
            z=np.sum(v)/(len(v)+8)
            if z>max(3,p.g.get(h,(0,))[0]) and b not in PAIR: p.g[h]=(z,b)
    def go(p,s): return pick(s,PAIR+((p.g[s.t//3600][1],) if s.t//3600 in p.g else ()))
class VolLine(Pol):
    """does the pair earn when the straddle has been falling or rising since the open? learned line, refuse below zero"""
    feat=True
    def day(p,s):
        P=[(d.X[k,7],np.clip(d.r[k],-12,20)) for d in p.B.H for k in np.where(np.isin(d.book,PAIR))[0]]; p.l=None
        if len(P)>=12: x,y=np.array(P).T; b=((x-x.mean())*(y-y.mean())).sum()/(((x-x.mean())**2).sum()+3*x.var()); p.l=(y.mean()-b*x.mean(),b)
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.l and p.l[0]+p.l[1]*p.B.now(s,[s.sigs[a[0]]])[0,7]<0: return None
        return a
class Combo:
    parts=(); need=1.          # share of voters that must agree
    def __init__(p): p.P=[c() for c in p.parts]
    def __call__(p,s):
        A=[q(s) for q in p.P]; a=pick(s,PAIR)
        if a is None: return None
        y=[x for x in A if x is not None]
        return a if len(y)>=p.need*len(A)-1e-9 else None
class C_PeakBad(Combo): parts=(PeakStop,BadCrowd)
class C_PeakElo(Combo): parts=(PeakStop,Elo)
class C_PeakLoss(Combo): parts=(PeakStop,BigLoss)
class C_Comm(Combo): parts=(BadCrowd,Elo,GoodLive,BigLoss,Boost,SimilarDays,Markov); need=.55
class C_Trust(Pol):
    """learn which advisers deserve trust: each adviser's refusals and approvals of past pair trades are scored; refuse when the trust-weighted vote is negative"""
    parts=(BadCrowd,Elo,GoodLive,BigLoss,Boost,SimilarDays,Markov,SideHedge)
    def init(p): p.P=[c() for c in p.parts]; p.w=np.ones(len(p.P)); p.log=[]
    def day(p,s):
        if p.log and p.B.H:
            d=p.B.H[-1]; R={(b,i):r for b,i,r in zip(d.book.tolist(),d.i.tolist(),d.r.tolist())}
            for k,v in p.log:
                if k in R: p.w*=np.exp(.15*np.clip(R[k],-12,20)/12*v)
        p.log=[]
    def go(p,s):
        v=np.array([1. if q(s) is not None else -1. for q in p.P]); a=pick(s,PAIR)
        if a is None: return None
        p.log.append(((s.sigs[a[0]].book,s.t),v)); return a if (p.w@v)/p.w.sum()>=0 else None
class DoubtExit(BigLoss):
    """instead of refusing, a doubtful trade is only given a quick exit"""
    q=.3; ex="after +5 keep +1"
    def go(p,s): a=pick(s,PAIR); return None if a is None else (a if Gate.go(p,s) else (a[0],p.ex))
class DoubtExit2(DoubtExit): ex="sell +10, stop -10"
class LockTight(PeakStop):
    """past the usual best point the pair may go on, but with a 5 % stop"""
    def go(p,s): a=pick(s,PAIR); return None if a is None else (a if PeakStop.go(p,s) else (a[0],"stop -5"))
class GuestGate(LCB):
    """the best lower-bound guest, but only its signals that a stop-loss model finds among the safest third, one a day"""
    feat=True
    def init(p): p.m=BigLoss(); p.m.q=.67
    def go(p,s):
        a=pick(s,PAIR); b=pick(s,p.g) if a is None and not any(x.book in p.g for x in s.mine) else None
        if b and p.m.B.day is not None: 
            p.m.B.see(s) if p.m.B.day==s.day else p.m(s)
            if p.m.m is None or p.m.m(p.m.sc(p.m.B.now(s,[s.sigs[b[0]]])))[0]<p.m.th: b=None
        else: p.m(s)
        return a or b
class C_LossBad(Combo): parts=(BigLoss,BadCrowd)
MECHS=[
dict(name='chance line', how='A logistic line on 16 readings (index moves, range, straddle, crowd, results so far today) is refitted each morning on all past paper trades; refuse a pair trade scoring in the lowest 30 % of past pair trades.', make=Logit),
dict(name='profit line', how='Same readings, but a straight line that predicts the size of the result, refitted each morning; refuse the lowest 30 %.', make=Ridge),
dict(name='nearest neighbours', how='Find the 40 past situations most like this one; refuse the pair trade when their average result is in the lowest 30 % of what pair trades have had.', make=KNN),
dict(name='naive Bayes', how='Each reading votes on its own, by how often winners and losers fell in its four bands; refuse the lowest 30 %.', make=NB),
dict(name='small decision tree', how='Three yes/no questions learned each morning from all past trades; refuse the pair trade if its branch is among the lowest 30 %.', make=Tree),
dict(name='boosted yes/no questions', how='25 small yes/no rules, each correcting the ones before, refitted each morning; refuse the lowest 30 %.', make=Boost),
dict(name='random forest', how='40 random three-question boxes averaged (fixed seed); refuse the lowest 30 %.', make=Forest),
dict(name='small neural network', how='A six-cell network trained each morning on past trades (fixed seed); refuse the lowest 30 %.', make=MLP),
dict(name='full-stop alarm', how='A logistic line learns only the chance of a full loss (worse than -8 %); refuse the 30 % of pair trades with the highest chance.', make=BigLoss),
dict(name='never seen before', how='Refuse a pair trade when the situation is in the oddest fifth, that is, least like anything in past sessions.', make=Novel),
dict(name='facts on the signal', how='A logistic line on the facts printed with each signal (trend strength, spread, volatility, breadth and so on); refuse the lowest 30 %.', make=SignalFacts),
dict(name='any book, top one per cent', how='Pair first; any other book with a positive past may trade when the chance line puts its signal in the top 1 % of all past trades.', make=OpenLogit),
dict(name='safest guest', how='Pair plus one guest a day: the paper book with the best past average after taking off one unit of doubt.', make=LCB),
dict(name='Thompson guest', how="Pair plus one guest a day, chosen by a random draw from each book's possible true average (fixed seed).", make=Thompson),
dict(name='drifting averages', how="Each book's true average is tracked as it drifts; pair books play while theirs is above zero, and one guest joins only if its lower bound is above zero.", make=Kalman),
dict(name='guest for losing days', how="The book that did best on the pair's past losing days may trade, but only while the account is down today.", make=Hedger),
dict(name='guest only in silence', how='The safest guest may trade only when two hours have passed without any account trade.', make=LateGuest),
dict(name='guest of the hour', how='Pair plus, in each clock hour, the book with the best past average in that hour, if above +3 % a trade.', make=HourGuest),
dict(name='family-weighted guest', how="Book averages are pulled toward their family's; the best such book gets one trade a day, only while the account is not in profit.", make=FamilyBayes),
dict(name='guest through the alarm', how='The safest guest gets one trade a day, and only a signal the full-stop alarm puts among the safest third of pair trades.', make=GuestGate),
dict(name='learned day stop', how='16 day-stop rules (profit, loss, trade count, clock) are replayed on all past days; today uses the one with the best record so far.', make=LearnStop),
dict(name='usual best point', how="Stop buying for the day once the day's profit is above the middle one of the pair's best points of past days (at least +8 %).", make=PeakStop),
dict(name='tight after the usual best', how='Past that usual best point the pair may go on, but only with a 5 % stop.', make=LockTight),
dict(name='go on or go home', how='Learns from replayed days whether going on from this state (profit so far, trades done) helped or hurt the day; stop where it hurt.', make=QTable),
dict(name='learned rest after a loss', how='Rest 0 to 90 minutes or the whole day after a loss, whichever would have served past days best.', make=Pause),
dict(name='exit bandit', how="Four exits compete (own, stop -10, sell +15, sell +20 with stop -10); each trade uses the one with the best optimistic average of the account's own trades.", make=ExitBandit),
dict(name='quick exit when in doubt', how='Take every pair trade, but one flagged by the full-stop alarm sells at +10 % with a 10 % stop.', make=DoubtExit2),
dict(name='after-the-last-trade habit', how='Refuse when this book, after a last pair trade with the same result and the same or other side, has lost on average (shrunk).', make=Markov),
dict(name='trade number', how='Refuse the first, second, third... trade of the day if that number has lost on average so far.', make=KthTrade),
dict(name='book by clock', how='Refuse a pair book in a 45-minute slot where its past average is negative (shrunk).', make=HourTab),
dict(name='kind of day', how='Refuse when the pair book has lost on past days of this kind (expiry, eve, trade with or against the opening gap).', make=DayKind),
dict(name='five most similar days', how="Compare today's path up to this minute with past days; refuse when pair trades after this time lost on the five nearest.", make=SimilarDays),
dict(name='one learned fact', how="The one yes/no reading that splits the pair's own record most clearly is found each morning; refuse its losing side.", make=OneRule),
dict(name='yesterday decides', how='Each pair book plays today only if, after days like its last one (won or lost), its next day was not a loser.', make=DayMarkov),
dict(name='bench on a slump', how='Bench a pair book while its running slump on paper is deeper than 25 points; it returns when paper trades mend it.', make=Cusum),
dict(name='is the tape working', how='Every finished paper trade moves the belief that signals are working now; no buying while the belief is low.', make=HMM),
dict(name='side weights', how="Calls and puts each carry a weight moved by today's finished paper trades; refuse the clearly weaker side.", make=SideHedge),
dict(name='share of winners today', how="A learned line from the share of paper trades won so far today to the pair's result; refuse when it says below zero.", make=Breadth),
dict(name='crowded entry', how="A learned line from the number of books that just bought the same side to the pair's result; refuse when below zero.", make=CrowdLine),
dict(name='straddle direction', how="A learned line from the straddle's last 15 minutes to the pair's result; refuse when below zero.", make=VolLine),
dict(name='losers on my side', how='Contrarian: refuse when, in the last 15 minutes, proven losing books on the same side outnumber those on the other side by more than two.', make=BadCrowd),
dict(name="good books' open trades", how='Books with a positive past vote with their open trades, weighted by past average; refuse when the vote is against the trade.', make=GoodLive),
dict(name='Elo top 25', how='Books trading in the same 20 minutes play matches and earn ratings; refuse when the open trades of the 25 top-rated books lean the other way.', make=Elo),
dict(name='friends and strangers', how='Learns for each other book whether its presence went with better or worse pair trades; refuse when those present are a bad sign.', make=Friends),
dict(name='usual best + full-stop alarm', how='Stop for the day at the usual best point, and refuse trades the full-stop alarm flags.', make=C_PeakLoss),
dict(name='usual best + Elo', how="Stop for the day at the usual best point, and refuse when the top-rated books' open trades lean the other way.", make=C_PeakElo),
dict(name='usual best + losers on my side', how='Stop for the day at the usual best point, and refuse when proven losing books crowd the same side.', make=C_PeakBad),
dict(name='alarm + losers on my side', how='Refuse when either the full-stop alarm or the losing-books crowd says no.', make=C_LossBad),
dict(name='committee of seven', how='Seven learners vote (losers crowd, Elo, good books, alarm, boosted, similar days, habit); take the pair trade only when at least four agree.', make=C_Comm),
dict(name='trusted advisers', how='Eight learners vote, each weighted by how right its past yes and no were on pair trades; refuse when the weighted vote is negative.', make=C_Trust)]
