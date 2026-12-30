from b2 import *
class SVM(Gate):
    def fit(p,Z,r,w,bk):
        A=np.c_[Z,np.ones(len(Z))]; y=np.where(r>0,1.,-1.); b=np.zeros(A.shape[1])
        for t in range(1,200): m=y*(A@b)<1; b-=1/(.1*(t+20))*(.1*b-(A[m]*y[m,None]).sum(0)/len(y))
        return lambda Q:Q@b[:-1]
class LDA(Gate):
    def fit(p,Z,r,w,bk): a=r>5; c=r<-5; S=np.cov(Z[a|c].T)+.3*np.eye(NF); b=np.linalg.solve(S,Z[a].mean(0)-Z[c].mean(0)); return lambda Q:Q@b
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
class Percep(Gate):
    """averaged online perceptron, one pass in time order"""
    def fit(p,Z,r,w,bk):
        j=np.arange(max(0,len(r)-6000),len(r)); b=np.zeros(NF); A=np.zeros(NF)
        for z,y in zip(Z[j],np.sign(r[j])):
            m=y*(z@b)
            if m<1: b+=min(.02,(1-m)/(z@z+1))*y*z
            A+=b
        return lambda Q:Q@A
class BLR(Gate):
    """bayesian line: average minus one unit of its own doubt"""
    def fit(p,Z,r,w,bk):
        u=bk; y=np.clip(r,-15,25); S=np.linalg.inv(Z.T@Z/400+np.eye(NF)); b0=S@(Z.T@(y-y.mean())/400); S2=np.linalg.inv(Z[u].T@Z[u]/144+np.linalg.inv(S/4)); b=b0+S2@(Z[u].T@((y-y[u].mean()*1.)[u]-Z[u]@b0)/144)
        return lambda Q:Q@b-np.sqrt(((Q@S2)*Q).sum(1))
class BigLoss(Gate):
    """predicts only the chance of a full stop"""
    def fit(p,Z,r,w,bk): b=irls(Z,r<-8); return lambda Q:-(Q@b[:-1])
class Centroid(Gate):
    def fit(p,Z,r,w,bk): a=np.median(Z[r>8],0); c=np.median(Z[r<-8],0); return lambda Q:((Q-c)**2).sum(1)-((Q-a)**2).sum(1)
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
from learn_base import _path
class SimilarGuest(SimilarDays):
    """on the five past days most like today (gap, expiry, volatility level) the book with the best typical day is guest from the start"""
    def day(p,s):
        p.g=()
        if len(s.past)<8: return
        D=sorted((abs((h[1]["gap"] or 0)-(s.facts["gap"] or 0))/100+2*(h[1]["expiry"]!=s.facts["expiry"])+(h[1]["eve"]!=s.facts["eve"]),n) for n,h in enumerate(s.past))[:6]; v=[]
        for b in sorted({b for h in s.past for b in h[2]}):
            x=[np.clip(np.sum(s.past[n][2][b]),-20,20) for _,n in D if b in s.past[n][2]]
            if len(x)>=4 and b not in PAIR: v.append((np.median(x),b))
        p.g=(max(v)[1],) if v and max(v)[0]>0 else ()
    def go(p,s): return pick(s,PAIR+p.g)
class Clusters(Pol):
    """books that trade alike are one voice: group by shared entry times, one vote a group, votes weighted by the group's past average; needs non-negative vote"""
    def day(p,s):
        p.v={}
        if not p.ready: return
        S=defaultdict(set); R=defaultdict(list)
        for n,d in enumerate(p.B.H[-8:]):
            for b,i,x,r in zip(d.book.tolist(),d.i.tolist(),d.rr.tolist(),d.r.tolist()): S[b].add((n,i//180,x)); R[b].append(np.clip(r,-15,20))
        G=[]
        for b in sorted(S,key=lambda b:-len(S[b])):
            for g in G:
                if len(S[b]&S[g[0]])>.5*min(len(S[b]),len(S[g[0]])): g.append(b); break
            else: G.append([b])
        for n,g in enumerate(G):
            x=sum((R[b] for b in g),[]); 
            for b in g: p.v[b]=(n,np.sum(x)/(len(x)+30))
    def go(p,s):
        a=pick(s,PAIR)
        if a and p.v:
            r=s.sigs[a[0]].rr; V={}
            for x in s.recent:
                if x.book in p.v and x.book not in PAIR: n,w=p.v[x.book]; V[n]=(1 if x.rr==r else -1)*w
            if sum(V.values())<-.5: return None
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
class Borda(Pol):
    """each past day ranks all books by its result; average rank picks the guest"""
    def day(p,s):
        R=defaultdict(list)
        for h in s.past:
            v=sorted((np.sum(x),b) for b,x in h[2].items())
            for n,(q,b) in enumerate(v): R[b].append(n/len(v))
        c=[((np.sum(v)+2.5)/(len(v)+5),b) for b,v in R.items() if b not in PAIR]; p.g=(max(c)[1],) if len(s.past)>=5 else ()
    def go(p,s): return pick(s,PAIR+p.g)
class Halving(Pol):
    """knock-out: every fifth session the worse half of the paper books is dropped for good on the last five days; the leader of the survivors is guest"""
    def init(p): p.al=None
    def day(p,s):
        p.g=()
        if len(s.past)<5: return
        sc=lambda b,H:np.sum([np.clip(np.sum(h[2][b]),-30,30) for h in H if b in h[2]])
        if p.al is None: p.al=sorted({b for h in s.past for b in h[2]}-set(PAIR))
        if len(s.past)%5==0 and len(p.al)>3: p.al=sorted(p.al,key=lambda b:-sc(b,s.past[-5:]))[:max(3,len(p.al)//2)]
        p.g=(max(p.al,key=lambda b:sc(b,s.past)),)
    def go(p,s): return pick(s,PAIR+p.g)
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
M=[SVM,LDA,MLP,Boost,Percep,BLR,BigLoss,Centroid,Novel,Forest,SignalFacts,OpenLogit,SimilarDays,SimilarGuest,Clusters,Pause,Borda,Halving,Breadth]
MECHS=[dict(name=c.__name__,how="",make=c) for c in M]
