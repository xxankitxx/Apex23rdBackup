import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50/agent_record")
from lib import *; import b2; from b2 import *; M.clear(); import b3; M=[]
def addw(n,prep,seats=None,**k):
    def mk():
        w=W(prep,**k)
        if seats: w.pick=lambda p,f:(w.setup(p,f),seats(p,f))[1]
        return w
    M.append(dict(name=n,how="",make=mk))
lean=lambda s,x,G:sum((o.rr==x.rr)-(o.rr!=x.rr) for o in s.recent if o.book in G)
against=lambda s,x,G:any(o.book in G and o.rr!=x.rr for o in s.live)
def med(p): x=A(pday(p)); w=x[x>0]; return np.median(w) if len(w) else 99
prep=lambda p,f:(set(good(p,10)),bad(p,15),med(p))
V=lambda s,x,z:not against(s,x,z.info[0]); K=lambda s,x,z:lean(s,x,z.info[1])<=0
G=lambda s,z:s.pnl>=z.info[2]
B2=benched(2)
fam3=b3.fame(0)
sub=lambda base:lambda p,f:base(p,f)+["*"]+[b for b in plus({b:cap(days(p)[b]) for b in cand(p)},1) if b not in PAIR]
pr=lambda p,f:PAIR
addw("veto+stop",prep,take=V,stop=G); addw("bench+stop",prep,B2,stop=G); addw("bench+veto",prep,B2,take=V); addw("bench+veto+stop",prep,B2,take=V,stop=G)
addw("crowd+stop",prep,take=K,stop=G); addw("crowd+veto",prep,take=lambda s,x,z:K(s,x,z) and V(s,x,z)); addw("crowd+bench",prep,B2,take=K); addw("all four",prep,B2,take=lambda s,x,z:K(s,x,z) and V(s,x,z),stop=G)
addw("crowd or veto votes",prep,take=lambda s,x,z:K(s,x,z) or V(s,x,z))
def late(q,h): return lambda s,x,z:(x.book in PAIR and q(s,x,z)) or (x.book not in PAIR and s.min>=h and not s.mine)
yes=lambda s,x,z:True
for h in(135,195,225): addw(f"quiet {h}",prep,sub(pr),take=late(yes,h))
addw("bench+late165",prep,sub(B2),take=late(yes,165)); addw("bench+veto+late165",prep,sub(B2),take=late(V,165)); addw("bench+veto+stop+late",prep,sub(B2),take=late(V,165),stop=G)
addw("fame+veto",prep,fam3,take=V); addw("fame+crowd",prep,fam3,take=K); addw("fame+crowd+stop",prep,fam3,take=K,stop=G)
for k in(3,8): addw(f"good vs worst crowd {k}",prep,lambda p,f:good(p,10),take=lambda s,x,z,k=k:lean(s,x,z.info[1])<=-k)
addw("pair + good vs worst crowd 8",prep,lambda p,f:PAIR+[b for b in good(p,10) if b not in PAIR],take=lambda s,x,z:x.book in PAIR or lean(s,x,z.info[1])<=-8)
for n in(3,15): addw(f"veto top{n}",lambda p,f,n=n:set(good(p,n)),take=lambda s,x,z:not against(s,x,z.info))
addw("veto by 2",prep,take=lambda s,x,z:len({o.book for o in s.live if o.book in z.info[0] and o.rr!=x.rr})<2)
def lossrun(n):
    def f(p,fa): T=trades(p); return [b for b in PAIR if not(len(T.get(b,[]))>=n and max(T[b][-n:])<=0)]
    return f
for n in(2,3): addw(f"last {n} trades lost rests",prep,lossrun(n))
def bigday(p,f): x=pday(p); return x[-1]>=np.percentile(x,75)
addw("after big day one trade",bigday,stop=lambda s,z:z.info and len(s.mine)>=1)
addw("tug of war",prep,take=lambda s,x,z:lean(s,x,z.info[0])*3-lean(s,x,z.info[1])>=0)
addw("capped1+veto+crowd",prep,lambda p,f:plus({b:cap(days(p)[b]) for b in cand(p)},1),take=lambda s,x,z:K(s,x,z) and V(s,x,z))
addw("capped1+crowd",prep,lambda p,f:plus({b:cap(days(p)[b]) for b in cand(p)},1),take=K)
for t in(-1,2,4): addw(f"crowd lean<={t}",prep,take=lambda s,x,z,t=t:lean(s,x,z.info[1])<=t)
MECHS=M
