from mech import *
from lab import ev
from collections import Counter
import math
I=[]
def T_(n,f,b=PAIR,ex="own",g=False): I.append((n,P(f,b,ex,g)))
yes=lambda s,c,x:True
GOOD=(A,O,L,E,Q,T,B)
sg=lambda x:1 if up(x) else -1
# today's papers graded by state
def today(key,n,thr,pool=None):
    def f(s,c,x):
        r=[v for b,g,v in c.today if key(g)==key(x.f) and (pool is None or b in pool)]
        return len(r)<n or sum(v>0 for v in r)/len(r)>=thr
    return f
for b,bn in ((PAIR,""),(PAL," PAL"),(ALL," ALL")):
    T_("today regime paid >=.4"+bn,today(lambda g:g["regime"],10,.4),b,"own",True)
    T_("today vwap side paid >=.4"+bn,today(lambda g:g["vwap_side_with"],15,.4),b,"own",True)
    T_("today breadth side paid>=.45"+bn,today(lambda g:(g["breadth_dir"] or .5)>.5,15,.45),b,"own",True)
# book out while in the state it last lost in (paper), in while in state it last won
def lastlost(key,want):
    def f(s,c,x):
        r=[(g,v) for b,g,v in c.today if b==x.book]
        if not r: return True
        g,v=r[-1]; return v>0 or key(g)!=key(x.f)
    return f
for b,bn in ((PAIR,""),(PAL," PAL"),(ALL," ALL")): T_("book barred in state of its last loss"+bn,lastlost(lambda g:(g["regime"]),0),b,"own",True); T_("book barred vwap state last loss"+bn,lastlost(lambda g:g["vwap_side_with"],0),b,"own",True)
# latch
def latch(s,c):
    if "p" not in c.v:
        r=[z["rng"] for z in c.h if z["rng"]]
        if s.min<40 or not r: return PAIR
        c.v["p"]=PAIR if med(r)>1 else PAL
    return c.v["p"]
T_("latch: narrow opening adds Leader",yes,latch)
def latch2(s,c):
    if s.min<45: return PAIR
    if "p" not in c.v:
        r=Counter(z["reg"] for z in c.h); c.v["p"]=(A,) if r["RANGE"]+r["EXHAUSTION"]>.4*sum(r.values()) else PAL
    return c.v["p"]
T_("latch regime count",yes,latch2)
T_("budget: RE 1 trade",lambda s,c,x:x.f["regime"] not in("RANGE","EXHAUSTION") or not s.mine); T_("budget RE 1 PAL",lambda s,c,x:x.f["regime"] not in("RANGE","EXHAUSTION") or not s.mine,PAL)
# hysteresis of breadth
def hyst(hi_,lo_):
    def f(s,c,x):
        st=0
        for z in c.h:
            if z["br"] is None: continue
            if z["br"]>=hi_: st=1
            elif z["br"]<=1-hi_: st=-1
            elif st==1 and z["br"]<lo_ or st==-1 and z["br"]>1-lo_: st=0
        return st*sg(x)
    return f
for a,b_ in ((.75,.5),(.85,.5),(.7,.4)):
    h=hyst(a,b_); T_(f"breadth latch {a} no against",lambda s,c,x,h=h:x.book==A or h(s,c,x)>=0,PAL); T_(f"breadth latch {a} with only L/O",lambda s,c,x,h=h:x.book==A or h(s,c,x)>0,PAL); T_(f"breadth latch {a} engaged",lambda s,c,x,h=h:h(s,c,x)!=0); T_(f"breadth latch {a} engaged PAL",lambda s,c,x,h=h:h(s,c,x)!=0,PAL)
# rv slope
def slope(key,m,sgn,tol=0):
    def f(s,c,x):
        v=c.last(key,s.t,m); return len(v)<4 or sgn*(v[-1]-v[0])>=tol
    return f
for m in (10,20): T_(f"rv rising {m}",slope("rv",m,1,-.5)); T_(f"rv rising {m} PAL",slope("rv",m,1,-.5),PAL); T_(f"rv falling {m} PAL",slope("rv",m,-1,-.5),PAL)
T_("er falling 30 leader",lambda s,c,x:x.book!=L or slope("er",30,-1)(s,c,x),PAL)
def spent(s,c,x):
    v=c.last("m3",s.t,15); return x.book!=L or not v or (max(abs(z) for z in v)>=30 and abs(v[-1])<=20)
T_("leader after impulse spent",spent,PAL)
def comp2dir(s,c,x):
    r=c.last("reg",s.t,20); return x.book!=L or (r[-1] in("DIRECTIONAL","BREAKOUT") and "COMPRESSION" in r)
T_("Leader on squeeze->direction",comp2dir,PAL)
def rlow(s,c,x):
    v=sorted(c.last("rv",s.t,400)); return len(v)<20 or x.f["rv15_spot"] is None or x.f["rv15_spot"]>v[len(v)//5]
T_("rv not in lowest fifth",rlow); T_("rv not lowest fifth PAL",rlow,PAL); T_("rv not lowest fifth ALL",rlow,ALL)
def live(k): return lambda s,c,x:not x.f["rv15_spot"] or x.f["rv15_spot"]>=k*x.f["vix"]
for k in (.6,.7,.8,.9,1.0): T_(f"rv>={k} vix",live(k)); T_(f"rv>={k} vix PAL",live(k),PAL); T_(f"rv>={k} vix ALL",live(k),ALL)
T_("live then full, dull only noRE",lambda s,c,x:live(.7)(s,c,x) or x.f["regime"] not in("RANGE","EXHAUSTION")); T_("live full else noRE PAL",lambda s,c,x:live(.7)(s,c,x) or x.f["regime"] not in("RANGE","EXHAUSTION") and x.book!=L,PAL)
T_("vix>=16",lambda s,c,x:hi(x,"vix",15.6)); T_("breadth ext .7/.3",lambda s,c,x:x.f["breadth_dir"] is None or abs(x.f["breadth_dir"]-.5)>=.2);T_("breadth ext .8/.2",lambda s,c,x:x.f["breadth_dir"] is None or abs(x.f["breadth_dir"]-.5)>=.3)
if __name__=="__main__": ev(I)
