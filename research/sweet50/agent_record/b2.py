import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50/agent_record")
from lib import *
A=np.array; M=[]
def add(n,f,**k): M.append(dict(name=n,how="",make=lambda:Panel(f,**k)))
def bysess(past,b): return [sum(S[b]) if b in S else None for d,f,S in past]
def pday(past): return [sum(sum(S.get(b,[])) for b in PAIR) for d,f,S in past]
cap=lambda x:np.mean(np.clip(x,-30,30))-5*np.mean(A(x)<0)
def plus(sc,k,floor=0): return PAIR+[b for b in top({b:v for b,v in sc.items() if fam(b) not in("apex","spot_orb")},k,True,floor)]
def cand(p,q=8): return [b for b in pool(p,.5,q) if b not in PAIR]
def complement(k): 
    def f(p,fa):
        L=[i for i,x in enumerate(pday(p)) if x<=0]
        return plus({b:cap([x for x in (bysess(p,b)[i] for i in L) if x is not None] or [-9]) for b in cand(p)},k)
    return f
def same(key,k,alone=False,mn=2):
    def f(p,fa):
        q=[x for x in p if key(x[1],x[2])==key(fa,None)]
        if len(q)<mn: return PAIR
        D=days(q); sc={b:cap(D[b]) for b in cand(p) if len(D.get(b,[]))>=mn}
        return top(sc,k) or PAIR if alone else plus(sc,k)
    return f
def benched(n):
    def f(p,fa):
        D=days(p); out=[]
        for b in PAIR:
            if len(D.get(b,[]))<n or max(D[b][-n:])>0: out.append(b)
        return out
    return f
def order(p,fa):
    D=days(p); return sorted(PAIR,key=lambda b:-np.mean(D.get(b,[0])[-5:]))
def good(p,n,q=8): D=days(p); return top({b:cap(D[b]) for b in pool(p,.5,q)},n)
class W(Panel):
    def __init__(z,prep,**k): super().__init__(lambda p,f:(z.setup(p,f),PAIR)[1],**k); z.prep=prep
    def setup(z,p,f): z.info=z.prep(p,f)
def addw(n,prep,**k): M.append(dict(name=n,how="",make=lambda:W(prep,**k)))
opp=lambda r:"PE" if r=="CE" else "CE"
for k in(1,2): add(f"complement {k}",complement(k)); add(f"kind+pair {k}",same(lambda f,S:kind(f),k)); add(f"weekday+pair {k}",same(lambda f,S:f["weekday"],k)); add(f"kind alone {k}",same(lambda f,S:kind(f),k,True))
gs=lambda f,S:0 if f.get("gap") is None else int(np.sign(f["gap"])*(abs(f["gap"])>50))
add("gap like today",same(gs,1)); 
for n in(1,2,3): add(f"benched after {n}",benched(n))
add("order by form",order)
for n in(5,10,20):
    addw(f"veto top{n} open other side",lambda p,f,n=n:set(good(p,n)),take=lambda s,x,z:not any(o.book in z.info and o.rr!=x.rr for o in s.live))
    addw(f"need top{n} recent same",lambda p,f,n=n:set(good(p,n)),take=lambda s,x,z:any(o.book in z.info and o.book not in PAIR and o.rr==x.rr for o in s.recent+s.sigs))
def wts(p,f): T=trades(p); return {b:np.mean(T[b])*len(T[b])/(len(T[b])+20) for b in T if b not in PAIR}
addw("weighted vote not against",wts,take=lambda s,x,z:sum(z.info.get(b,0)*(1 if r==x.rr else -1) for b,r in {(o.book,o.rr) for o in s.recent})>=0)
def wv(s,x,z):return sum(z.info.get(b,0)*(1 if r==x.rr else -1) for b,r in {(o.book,o.rr) for o in s.live})
addw("weighted vote live not against",wts,take=lambda s,x,z:wv(s,x,z)>=0)
addw("weighted vote live for",wts,take=lambda s,x,z:wv(s,x,z)>0)
def bad(p,n): D=trades(p); return {b for b in sorted(D,key=lambda b:np.sum(D[b]))[:n]}
for n in(5,15):
    addw(f"worst{n} crowd not with us",lambda p,f,n=n:bad(p,n),take=lambda s,x,z:sum((o.rr==x.rr)-(o.rr!=x.rr) for o in s.recent if o.book in z.info)<=0)
    addw(f"worst{n} crowd with us",lambda p,f,n=n:bad(p,n),take=lambda s,x,z:sum((o.rr==x.rr)-(o.rr!=x.rr) for o in s.recent if o.book in z.info)>=0)
def nth(p,f):
    o={}
    for d,ff,S in p:
        for b in PAIR:
            for i,r in enumerate(S.get(b,[])): o.setdefault((b,min(i,4)),[]).append(r)
    return {k:(np.sum(v)+3)/(len(v)) for k,v in o.items()}
def nt(s,x,z): return z.info.get((x.book,min(sum(t.book==x.book for t in s.done),4)),1)>0
addw("nth trade record",nth,take=nt)
def afterloss(p,f):
    o={}
    for d,ff,S in p:
        for b in PAIR:
            R=S.get(b,[])
            for a,c in zip(R,R[1:]): o.setdefault((b,a>0),[]).append(c)
    return {k:np.mean(v) for k,v in o.items() if len(v)>=3}
def al(s,x,z):
    q=[t for t in s.done if t.book==x.book]; return not q or z.info.get((x.book,q[-1].r>0),1)>0
addw("after win/loss record",afterloss,take=al)
def lims(p,f): x=A(pday(p)); w=x[x>0]; l=x[x<0]; return (np.median(w) if len(w) else 99, np.median(l) if len(l) else -99, np.percentile(w,75) if len(w) else 99)
addw("stop at median good day",lims,stop=lambda s,z:s.pnl>=z.info[0])
addw("stop at 75pc good day",lims,stop=lambda s,z:s.pnl>=z.info[2])
addw("stop at median bad day",lims,stop=lambda s,z:s.pnl<=z.info[1])
addw("stop both",lims,stop=lambda s,z:s.pnl<=z.info[1] or s.pnl>=z.info[2])
MECHS=M
