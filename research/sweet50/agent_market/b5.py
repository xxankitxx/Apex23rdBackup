from mech import *
from lab import ev
from collections import Counter
from b1 import rvrise, vixside
from b4 import rlow, slope, hyst, lastlost, spent
from b2 import dist, votes
from b3 import flips
import math
I=[]
def T_(n,f,b=PAIR,ex="own",g=False): I.append((n,P(f,b,ex,g)))
yes=lambda s,c,x:True
GOOD=(A,O,L,E,Q,T,B); NR=lambda s,c,x:x.f["regime"] not in("RANGE","EXHAUSTION")
al=rvrise(.8); coil=lambda s,c,x:x.book!=L or lo(x,"er60",.12); ext=lambda s,c,x:x.f["breadth_dir"] is None or abs(x.f["breadth_dir"]-.5)>=.2; h7=hyst(.75,.5)
OG=lambda s,c,x:x.book!=O or hi(x,"mv300",15)
def an(*f): return lambda s,c,x:all(q(s,c,x) for q in f)
T_("C alive+NR",an(al,NR)); T_("C alive+NR PAL",an(al,NR),PAL); T_("C alive+coil PAL",an(al,coil),PAL); T_("C NR(pair)+coil L",an(lambda s,c,x:x.book==L or NR(s,c,x),coil),PAL)
T_("C alive+NRpair+coil",an(al,coil,lambda s,c,x:x.book==L or NR(s,c,x)),PAL)
T_("C alive+NRpair+L",an(al,lambda s,c,x:x.book==L or NR(s,c,x)),PAL)
T_("C NR+ext",an(NR,ext)); T_("C NR+OG",an(NR,OG)); T_("C alive+OG+NR",an(al,OG,NR)); T_("C NR+OG+coil",an(coil,OG,lambda s,c,x:x.book==L or NR(s,c,x)),PAL); T_("C alive NR OG coil",an(al,coil,OG,lambda s,c,x:x.book==L or NR(s,c,x)),PAL)
T_("C rlow+NR",an(rlow,NR)); T_("C rlow+coil",an(rlow,coil),PAL); T_("C rlow + NRpair+L",an(rlow,lambda s,c,x:x.book==L or NR(s,c,x)),PAL)
T_("C latch+NR",an(NR,lambda s,c,x:h7(s,c,x)!=0)); T_("C map alive",al,lambda s,c:{"WARMING":PAIR,"UNCERTAIN":(A,T,E),"COMPRESSION":(A,O,Q),"DIRECTIONAL":PAIR,"RANGE":(L,),"BREAKOUT":(O,E)}.get(c.h[-1]["reg"],()))
T_("C OG+alive",an(al,OG)); T_("C OG+alive PAL",an(al,OG),PAL)
# learners
def feat(x):
    f=x.f; g=lambda k,d:d if f[k] is None else f[k]
    return [1,1. if f["vwap_side_with"] else -1.,(g("rv15_spot",10)-10)/3,2*g("breadth_dir",.5)-1,(g("er60",.13)-.13)/.1,(g("range_vs_norm",1)-1)/.4,1. if f["gex_regime"]!="MIXED" else -1.,1. if f["regime"] in("RANGE","EXHAUSTION") else -1.,max(-2,min(2,g("mv300",0)/25)),max(-2,min(2,g("day_move",0)/150))]
def logit(lr,thr,books,warm=60):
    def f(s,c,x):
        if not hasattr(c,"w"): c.w=[0.]*10; c.k=0
        for b,g,r in c.know[c.k:]:
            if b in GOOD:
                z=feat(type(x)(b,"CE",g)); p=1/(1+math.exp(-max(-20,min(20,sum(a*q for a,q in zip(c.w,z))))))
                c.w=[a+lr*((r>0)-p)*q-lr*.002*a for a,q in zip(c.w,z)]
        c.k=len(c.know)
        if c.k<warm: return True
        return sum(a*q for a,q in zip(c.w,feat(x)))>=thr
    return P(f,books,"own",True)
for t in (-.4,-.2,0): I.append((f"logit {t}",logit(.03,t,PAIR))); I.append((f"logit {t} PAL",logit(.03,t,PAL))); I.append((f"logit {t} ALL",logit(.03,t,ALL)))
def novel(q,near=True):
    def f(s,c,x):
        z=[g for b,g,r in c.know if b in GOOD]
        if len(z)<60: return True
        d=sorted(dist(x.f,g) for g in z)[4]; return (d<=q)==near
    return f
for q in (2,4,8): T_(f"familiar<={q}",novel(q),PAIR,"own",True); T_(f"familiar<={q} PAL",novel(q),PAL,"own",True)
def best(keyf,pool,n=4):
    def f(s,c):
        g=keyf(c.h[-1]); ck=(len(c.know),g)
        if c.v.get('ck')==ck: return c.v['cv']
        c.v['ck']=ck; c.v['cv']=z_(c,g); return c.v['cv']
    def z_(c,g):
        R={}
        for b,q,r in c.know:
            if b in pool and keyf(dict(reg=q["regime"],gex=q["gex_regime"],rv=q["rv15_spot"]))==g: R.setdefault(b,[]).append(r)
        sc={b:sum(R.get(b,[]))/(len(R.get(b,[]))+5) for b in pool}
        z=[b for b in sorted(pool,key=lambda b:-sc[b]) if sc[b]>0]
        return z[:n] if len(c.know)>150 else PAIR
    return f
for nm,k in (("regime",lambda h:h["reg"]),("gex",lambda h:h["gex"]),("rv",lambda h:0 if h["rv"] is None else 1+(h["rv"]>9)+(h["rv"]>11.5))):
    for n in (1,2,3): T_(f"best {n} books learnt by {nm}",yes,best(k,GOOD,n),"own",True)
def bayes(thr):
    keys=[lambda g:g["regime"],lambda g:g["vwap_side_with"],lambda g:g["gex_regime"],lambda g:(g["rv15_spot"] or 10)>10,lambda g:(g["breadth_dir"] or .5)>.5,lambda g:(g["er60"] or .13)>.13,lambda g:(g["range_vs_norm"] or 1)>1]
    def f(s,c,x):
        z=[(g,r>0) for b,g,r in c.know if b in GOOD]; W=[g for g,w in z if w]; Lz=[g for g,w in z if not w]
        if len(z)<80: return True
        return sum(math.log((sum(k(g)==k(x.f) for g in W)+5)/(len(W)+10)/((sum(k(g)==k(x.f) for g in Lz)+5)/(len(Lz)+10))) for k in keys)>=thr
    return f
for t in (-.2,0): T_(f"bayes {t}",bayes(t),PAIR,"own",True); T_(f"bayes {t} PAL",bayes(t),PAL,"own",True); T_(f"bayes {t} ALL",bayes(t),ALL,"own",True)
def stump(s,c,x):
    f=x.f
    if f["regime"] in("RANGE","EXHAUSTION"): return x.book==L and lo(x,"er60",.12)
    if not f["vwap_side_with"]: return (f["rv15_spot"] or 0)>=10
    return True
T_("tree",stump); T_("tree PAL",stump,PAL); T_("tree ALL",stump,ALL)
def oneperstate(key):
    def f(s,c,x):
        k=key(c.h[-1]); u=c.v.setdefault("u",set())
        if k in u: return False
        u.add(k); return True
    return f
T_("one trade per regime",oneperstate(lambda h:h["reg"])); T_("one per regime PAL",oneperstate(lambda h:h["reg"]),PAL); T_("one per regime ALL",oneperstate(lambda h:h["reg"]),ALL)
T_("one per vwapside x gex PAL",oneperstate(lambda h:(h["vw"],h["gex"])),PAL)
def seen(st,m,books=PAL):
    def f(s,c,x): return st not in c.last("reg",s.t,m)
    return f
for m in (15,45): T_(f"no EXH within {m}",seen("EXHAUSTION",m)); T_(f"no EXH within {m} PAL",seen("EXHAUSTION",m),PAL); T_(f"no RANGE within {m}",seen("RANGE",m))
T_("COMP recent only 30",lambda s,c,x:x.book==A or s.min<40 or "COMPRESSION" in c.last("reg",s.t,30),PAL)
T_("gex steady",lambda s,c,x:len(set(z["gex"] for z in c.h))<2 or c.h[-1]["gex"]==Counter(z["gex"] for z in c.h).most_common(1)[0][0]); T_("gex steady PAL",lambda s,c,x:c.h[-1]["gex"]==Counter(z["gex"] for z in c.h).most_common(1)[0][0],PAL)
if __name__=="__main__":
    import sys; n=int(sys.argv[1]); ev(I[n::2])
