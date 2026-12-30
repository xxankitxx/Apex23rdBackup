import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50/agent_record")
from lib import *; import b2; from b2 import *; M.clear(); import b3; from b3 import f_rep,knock,cover,C,council; M=[]
def add(n,f,**k): M.append(dict(name=n,how="",make=lambda:Panel(f,**k)))
def addw(n,prep,**k): M.append(dict(name=n,how="",make=lambda:W(prep,**k)))
add("replay pair",f_rep(2,0)); add("replay trio",f_rep(3,0)); add("replay third",f_rep(1,1)); add("knockout",knock)
def ptr(p): return [[r for b in PAIR for r in S.get(b,[])] for d,f,S in p]
def pc(q):
    def g(p,f): x=A(pday(p)); w=x[x>0]; return np.percentile(w,q) if len(w) else 99
    return g
for q in(25,40,60): addw(f"stop at {q}pc good day",pc(q),stop=lambda s,z:s.pnl>=z.info)
# loser allowance: losers on winning days
def allow(q):
    def g(p,f): v=[sum(r<=0 for r in R) for R in ptr(p) if sum(R)>0]; return np.percentile(v,q) if v else 9
    return g
for q in(50,75,90): addw(f"loser allowance {q}",allow(q),stop=lambda s,z:sum(m.r<=0 for m in s.mine)>z.info)
def cnt(q):
    def g(p,f): v=[len(R) for R in ptr(p) if sum(R)>0]; return np.percentile(v,q) if v else 9
    return g
for q in(50,75): addw(f"trade count {q}",cnt(q),stop=lambda s,z:len(s.mine)>=z.info)
def kindrec(p,f):
    q=[sum(R) for (d,ff,S),R in zip(p,ptr(p)) if kind(ff)==kind(f)]; return len(q)>=2 and np.mean(q)<=0
addw("bad kind one trade",kindrec,stop=lambda s,z:z.info and len(s.mine)>=1)
addw("bad kind rest",kindrec,stop=lambda s,z:z.info)
def wkrec(p,f): q=[sum(R) for (d,ff,S),R in zip(p,ptr(p)) if ff["weekday"]==f["weekday"]]; return len(q)>=2 and np.mean(q)<=0
addw("bad weekday one trade",wkrec,stop=lambda s,z:z.info and len(s.mine)>=1)
def agr(s,x,G): return any(o.book in G and o.rr==x.rr for o in s.recent) and not any(o.book in G and o.rr!=x.rr for o in s.live)
def careful(cond): return lambda p,f:(cond(p),set(good(p,10)))
ld=lambda p:pday(p)[-1]<0; ww=lambda p:min(pday(p)[-2:])>0
for n,c in(("after losing day",ld),("after winning day",lambda p:pday(p)[-1]>0),("after 2 wins",ww),("cool house",lambda p:b3.crowdwin(p[-1][2])<np.median([b3.crowdwin(x[2]) for x in p])),("hot house",lambda p:b3.crowdwin(p[-1][2])>=np.median([b3.crowdwin(x[2]) for x in p])),("always",lambda p:True)):
    addw(f"careful {n}",careful(c),take=lambda s,x,z:not z.info[0] or agr(s,x,z.info[1]))
    addw(f"one trade {n}",careful(c),stop=lambda s,z:z.info[0] and len(s.mine)>=1)
def league(m,w):
    def f(p,fa):
        T=list(PAIR)
        for i in range(w,len(p)+1):
            D=days(p[i-w:i]); sc={b:np.sum(np.clip(D.get(b,[0]),-30,30))/w for b in set(pool(p[:i]))|set(T)}
            lo=min(T,key=lambda b:sc[b]); C_=[b for b in sc if fam(b) not in {fam(t) for t in T if t!=lo} and b!=lo]
            hi=max(sorted(C_),key=lambda b:sc[b])
            if sc[hi]>sc[lo]+m: T[T.index(lo)]=hi
        return T
    return f
for m in(5,10,20): add(f"league {m}",league(m,8))
def benchsub(p,fa):
    D=days(p); g=[b for b in good(p,6) if b not in PAIR]; out=[]
    for b in PAIR:
        if len(D.get(b,[]))>=2 and max(D[b][-2:])<=0: 
            if g: out.append(g.pop(0))
        else: out.append(b)
    return out
add("bench2 with sub",benchsub)
# memory: keeps finished trades of earlier days with their times
class Mem(Panel):
    def __init__(z,build,ok,seats=lambda p,f:PAIR): super().__init__(seats); z.build=build; z.ok=ok; z.H=[]; z.last=None; z.take=lambda s,x,_:z.ok(s,x,z.info)
    def __call__(z,s):
        if z.last and z.last[0]!=s.day: z.H.append(z.last)
        if z.day!=s.day: z.info=z.build(z.H,s) if len(z.H)>=z.warm else None
        z.last=(s.day,s.done); return super().__call__(s)
def addm(n,b,o,**k): M.append(dict(name=n,how="",make=lambda:Mem(b,o,**k)))
def clock(w,who):
    def g(H,s):
        G=set(PAIR) if who=="pair" else set(good(s.past,10)); o={}
        for d,D in H:
            for t in D:
                if t.book in G: o.setdefault(t.i//(60*w),[]).append(t.r)
        return w,{k:(np.sum(v)+2)/len(v) for k,v in o.items() if len(v)>=4}
    return g
for w in(30,60): 
    for who in("pair","good"): addm(f"clock {w} {who}",clock(w,who),lambda s,x,I:I[1].get(s.min//I[0],1)>0)
def company(sign):
    def g(H,s):
        o={}
        for d,D in H:
            P=[t for t in D if t.book in PAIR]
            for t in P:
                for b in {u.book for u in D if u.book not in PAIR and u.i<=t.i<u.o and ((u.rr==t.rr)==(sign>0))}: o.setdefault(b,[]).append(t.r)
        return {b:np.sum(v)/(len(v)+5) for b,v in o.items() if len(v)>=4}
    return g
addm("company same",company(1),lambda s,x,I:np.sum([I.get(b,0) for b in {o.book for o in s.live if o.rr==x.rr}])>=0)
addm("company opposite",company(-1),lambda s,x,I:np.sum([I.get(b,0) for b in {o.book for o in s.live if o.rr!=x.rr}])>=0)
def siderec(n):
    def g(H,s):
        o={"CE":[],"PE":[]}
        for d,D in H[-n:]:
            for t in D:
                if t.book in PAIR: o[t.rr].append(t.r)
        return {k:np.sum(v) for k,v in o.items()}
    return g
addm("side record 5",siderec(5),lambda s,x,I:I[x.rr]>=0); addm("side record 10",siderec(10),lambda s,x,I:I[x.rr]>=0)
def crowdr(H,s): # how many books are open the same way when pair wins vs loses
    W=[];L=[]
    for d,D in H:
        for t in D:
            if t.book in PAIR: (W if t.r>0 else L).append(sum((u.rr==t.rr)-(u.rr!=t.rr) for u in D if u.i<t.i<u.o))
    return (np.median(W),np.median(L)) if W and L else None
addm("crowd like winners",crowdr,lambda s,x,I:I is None or (lambda c:abs(c-I[0])<=abs(c-I[1]))(sum((o.rr==x.rr)-(o.rr!=x.rr) for o in s.live)))
def gapw(H,s): # rest after a trade: gap between trades
    a={0:[],1:[]}
    for d,D in H:
        q=sorted([t for t in D if t.book in PAIR],key=lambda t:t.i)
        for u,v in zip(q,q[1:]): a[int(v.i-u.o>1200)].append(v.r)
    return {k:np.mean(v) if len(v)>3 else 1 for k,v in a.items()}
addm("rest gap record",gapw,lambda s,x,I:not s.mine or I[int(s.t-s.mine[-1].o>1200)]>0)
for n in(8,15,25):
    addw(f"worst{n} avg crowd not with us",lambda p,f,n=n:(lambda T:set(sorted([b for b in T if len(T[b])>=2*len(p)],key=lambda b:np.mean(T[b]))[:n]))(trades(p)),take=lambda s,x,z:sum((o.rr==x.rr)-(o.rr!=x.rr) for o in s.recent if o.book in z.info)<=0)
for n in(10,20): addw(f"worst{n} sum not with us",lambda p,f,n=n:bad(p,n),take=lambda s,x,z:sum((o.rr==x.rr)-(o.rr!=x.rr) for o in s.recent if o.book in z.info)<=0)
MECHS=M
