import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50/agent_record")
from lib import *; import b2; from b2 import *
M.clear(); from itertools import combinations
def elo(p):
    E={}
    for d,f,S in p:
        v={b:sum(r) for b,r in S.items()}; q=sorted(v,key=v.get); n=len(q)
        ex={b:E.get(b,1500) for b in q}; m=np.mean(list(ex.values()))
        for i,b in enumerate(q): E[b]=ex[b]+40*(i/(n-1)-1/(1+10**((m-ex[b])/400)))
    return E
def f_elo(k,core):
    def f(p,fa): E=elo(p); sc={b:E[b]-1500 for b in pool(p)}; return plus(sc,k) if core else top(sc,k)
    return f
add("elo 2",f_elo(2,0)); add("elo+pair 1",f_elo(1,1))
def borda(k,core):
    def f(p,fa):
        D=days(p);T=trades(p);B=pool(p); s={b:0 for b in B}
        for g in(lambda b:np.mean(D[b]),lambda b:np.mean(A(D[b])>0),lambda b:min(D[b]),lambda b:np.median(D[b]),lambda b:np.mean(A(T[b])>0)):
            for i,b in enumerate(sorted(B,key=g)): s[b]+=i
        return plus(s,k) if core else top(s,k)
    return f
add("borda 2",borda(2,0)); add("borda+pair 1",borda(1,1))
def fame(core):
    def f(p,fa):
        D=days(p); inn={}
        for b in pool(p):
            st=False
            for i in range(5,len(D[b])+1):
                w=np.mean(A(D[b][:i][-8:])>0); st=(w>=.7) or (st and w>=.5)
            if st: inn[b]=np.mean(A(D[b])>0)
        return plus(inn,2) if core else (top(inn,3) or PAIR)
    return f
add("fame",fame(0)); add("fame+pair",fame(1))
def replay(p,B,n):
    V={b:A([0 if x is None else x for x in bysess(p,b)],float) for b in B}
    best=max(combinations(sorted(B),n),key=lambda c:(lambda t:np.minimum(t,30).sum()-5*(t<0).sum())(sum(V[b] for b in c)))
    return list(best)
def f_rep(n,core):
    def f(p,fa):
        D=days(p); B=top({b:cap(D[b]) for b in pool(p) if not(core and b in PAIR)},12,True,None)
        if core:
            V={b:A([0 if x is None else x for x in bysess(p,b)],float) for b in B+PAIR}; base=sum(V[b] for b in PAIR); g=lambda t:np.minimum(t,30).sum()-5*(t<0).sum()
            b=max(B,key=lambda b:g(base+V[b])); return PAIR+[b] if g(base+V[b])>g(base) else PAIR
        return replay(p,B,n)
    return f
add("replay pair",f_rep(2,0)); add("replay trio",f_rep(3,0)); add("replay third",f_rep(1,1))
def cover(p,fa):
    B=pool(p); W={b:{i for i,x in enumerate(bysess(p,b)) if x and x>0} for b in B}; L={b:{i for i,x in enumerate(bysess(p,b)) if x and x<0} for b in B}; got=set(); out=[]
    for _ in range(3):
        b=max(sorted(B),key=lambda b:len(W[b]-got)-len(L[b]-got)); 
        if len(W[b]-got)-len(L[b]-got)<=0: break
        out.append(b); got|=W[b]; B=[c for c in B if fam(c)!=fam(b)]
    return out
add("cover",cover)
def crowdwin(S): T=[r for v in S.values() for r in v]; return np.mean(A(T)>0)
def afterday(core):
    def f(p,fa):
        w=[crowdwin(S) for d,ff,S in p]; m=np.median(w); now=w[-1]>=m
        q=[p[i+1] for i in range(len(p)-1) if (w[i]>=m)==now]; D=days(q); sc={b:cap(D[b]) for b in (cand(p) if core else pool(p)) if len(D.get(b,[]))>=2}
        return plus(sc,1) if core else top(sc,2) or PAIR
    return f
add("after-day",afterday(0)); add("after-day+pair",afterday(1))
def knock(p,fa):
    D=days(p); B=top({b:cap(D[b]) for b in pool(p)},16,False,None); r=0
    while len(B)>2:
        q=p[-(3+3*r):]; E=days(q); B=[max((x,y),key=lambda b:np.sum(np.minimum(E.get(b,[0]),30))) for x,y in zip(B[:len(B)//2],B[::-1])]; r+=1
    return B
add("knockout",knock)
def dip(k,core):
    def f(p,fa):
        D=days(p); sc={b:cap(D[b]) for b in (cand(p) if core else pool(p)) if D[b][-1]<0 and np.mean(A(D[b])>0)>=.5}
        return plus(sc,k) if core else top(sc,k) or PAIR
    return f
add("dip 2",dip(2,0)); add("dip+pair",dip(1,1))
def hedge(p,fa):
    w={}
    for d,f,S in p:
        for b,r in S.items(): w[b]=w.get(b,0)+.02*np.clip(sum(r),-30,30)
    return top({b:np.exp(w[b])-1 for b in pool(p)},2)
add("hedge",hedge)
def peak(p,fa):
    D=days(p); sc={}
    for b in pool(p):
        c=np.cumsum(D[b]); 
        if c[-1]>=c.max() and c[-1]>0: sc[b]=np.mean(A(D[b])>0)
    return top(sc,2) or PAIR
add("at peak",peak)
def bound(p,fa): D=days(p); return top({b:np.mean(D[b])-np.std(D[b])/len(D[b])**.5 for b in pool(p)},2) or PAIR
add("lower bound",bound)
def few(p,fa): D=days(p);T=trades(p); return top({b:10-np.sum(A(T[b])<=0)/len(D[b]) for b in pool(p) if np.sum(T[b])>0 and len(T[b])/len(D[b])>=1},2) or PAIR
add("fewest losers",few)
def agree(p,fa): a=days(p[-5:]);b=days(p); B=set(top({x:cap(b[x]) for x in pool(p)},25,False)); return top({x:cap(a[x]) for x in B if x in a},2) or PAIR
add("two windows",agree)
def corr(sgn,k):
    def f(p,fa):
        x=A(pday(p),float); sc={}
        for b in cand(p):
            y=A([0 if v is None else v for v in bysess(p,b)],float)
            if y.sum()>0 and y.std()>0: sc[b]=1.01+sgn*np.corrcoef(np.clip(x,-30,30),np.clip(y,-30,30))[0,1]
        return plus(sc,k)
    return f
add("twin",corr(1,1)); add("unlike",corr(-1,1))
def payoff(p,fa):
    T=trades(p); sc={}
    for b in pool(p): t=A(T[b]); sc[b]=(t[t>0].sum()/max(1,-t[t<0].sum())-1)
    return top(sc,2)
add("payoff",payoff)
def mild(p,fa): T=trades(p); return top({b:100+min(T[b]) for b in pool(p) if np.mean(T[b])>0},2) or PAIR
add("mildest trade",mild)
def trwin(core):
    def f(p,fa): T=trades(p); sc={b:(np.sum(A(T[b])>0)+5)/(len(T[b])+10)-.5 for b in pool(p,.5,12)}; return plus(sc,1) if core else top(sc,2)
    return f
add("trade winrate",trwin(0)); add("trade winrate+pair",trwin(1))
def improve(p,fa): D=days(p); return top({b:np.mean(np.clip(D[b][len(D[b])//2:],-30,30))-np.mean(np.clip(D[b][:len(D[b])//2],-30,30)) for b in pool(p) if np.mean(D[b])>0},2) or PAIR
add("improving",improve)
# councils
def council(s,x,z):
    F={fam(o.book) for o in s.recent if o.book in z.info and o.rr==x.rr}|{fam(q.book) for q in s.sigs if q.book in z.info and q.rr==x.rr}; return len(F)
class C(Panel):
    """any council signal once `need` different families of council agree within 15 minutes"""
    def __init__(z,n,need,own=False,**k): super().__init__(lambda p,f:z.go(p),**k); z.n,z.need,z.own=n,need,own; z.take=z.ok
    def go(z,p): z.info=set(good(p,z.n)); return (PAIR if z.own else [])+[b for b in good(p,z.n) if not(z.own and b in PAIR)]
    def ok(z,s,x,_): return (z.own and x.book in PAIR) or council(s,x,z)>=z.need
for n,q in((8,2),(8,3),(15,3),(15,4)): M.append(dict(name=f"council {n}/{q}",how="",make=lambda n=n,q=q:C(n,q))); M.append(dict(name=f"pair+council {n}/{q}",how="",make=lambda n=n,q=q:C(n,q,True)))
class Prob(Panel):
    """third seat with a condition"""
    def __init__(z,cond,score=None): super().__init__(z.go); z.cond=cond; z.take=lambda s,x,_:x.book in PAIR or cond(s,x,z)
    def go(z,p,f): D=days(p); return plus({b:cap(D[b]) for b in cand(p)},1)
def addp(n,c): M.append(dict(name=n,how="",make=lambda:Prob(c)))
addp("sub one trade",lambda s,x,z:not any(m.book==x.book for m in s.mine))
addp("sub probation",lambda s,x,z:all(m.r>0 for m in s.mine if m.book==x.book))
for h in(75,105,165): addp(f"sub if quiet till {h}",lambda s,x,z,h=h:s.min>=h and not s.mine)
addp("sub if behind",lambda s,x,z:s.pnl<0)
addp("sub if ahead",lambda s,x,z:s.pnl>5)
addp("sub if own today good",lambda s,x,z:any(t.book==x.book for t in s.done) and all(t.r>0 for t in s.done if t.book==x.book))
MECHS=M
