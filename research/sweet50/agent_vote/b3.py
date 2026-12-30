exec(open('D:/ApexOptions/research/sweet50/agent_vote/mech.py').read().split('# ---- mechanisms')[0])
import numpy as np
T={}
def won(L): return sum(x.r>0 for x in L)/len(L) if L else None
def ns(v,rr,keep):
    a={fam(x.book) for x in v.s.live if x.rr==rr and keep(x)}; b={fam(x.book) for x in v.s.live if x.rr!=rr and keep(x)}; return len(a)-len(b)
def todaysum(v):
    if not hasattr(v,'ts'):
        v.ts=defaultdict(list)
        for x in v.s.done: v.ts[fam(x.book)].append(x.r)
    return v.ts
_p={}
def past(v):
    k=v.s.day
    if k not in _p:
        A=defaultdict(list)
        for d,f,B in v.s.past:
            for b,r in B.items(): A[fam(b)]+=r
        _p.clear(); _p[k]={f:np.mean(r) for f,r in A.items() if len(r)>=20}
    return _p[k]
T["winners vote"]=lambda v,x:ns(v,x.rr,lambda y:sum(todaysum(v)[fam(y.book)])>0)>=1
T["winners vote2"]=lambda v,x:ns(v,x.rr,lambda y:sum(todaysum(v)[fam(y.book)])>0)>=2
T["past earners vote"]=lambda v,x:ns(v,x.rr,lambda y:past(v).get(fam(y.book),0)>0)>=2
T["past losers against"]=lambda v,x:ns(v,x.rr,lambda y:past(v).get(fam(y.book),0)<0)<=0
T["side winning 45m"]=lambda v,x:(won(v.ended(x.rr,45)) or .5)>=(won(v.ended(opp(x.rr),45)) or .5)
T["rising 10m"]=lambda v,x:v.net(x.rr)>v.netat(x.rr,10)
T["rising3 10m"]=lambda v,x:v.net(x.rr)>=v.netat(x.rr,10)+3
T["persistent 5m"]=lambda v,x:v.net(x.rr)>=2 and v.netat(x.rr,5)>=2
T["persistent 10m"]=lambda v,x:v.net(x.rr)>=2 and v.netat(x.rr,10)>=2
T["flip 20m"]=lambda v,x:v.net(x.rr)>0 and v.netat(x.rr,20)<0
T["silent opp"]=lambda v,x:not v.rec(opp(x.rr),3) and bool(v.rec(opp(x.rr),15))
T["opp quiet families 5m"]=lambda v,x:len(v.rf(opp(x.rr),5))<=2
T["opp surrender"]=lambda v,x:len({fam(y.book) for y in v.ended(opp(x.rr),10) if y.r<=0})>=3
T["no fresh same losers"]=lambda v,x:len({fam(y.book) for y in v.ended(x.rr,10) if y.r<=0})<=2
T["survivors"]=lambda v,x:ns(v,x.rr,lambda y:y.i<=v.s.t-600)>=2
T["survivors1"]=lambda v,x:ns(v,x.rr,lambda y:y.i<=v.s.t-600)>=1
T["fresh votes"]=lambda v,x:ns(v,x.rr,lambda y:y.i>v.s.t-600)>=2
T["fade books against"]=lambda v,x:any(fam(y.book)in("fade",) and y.rr!=x.rr for y in v.s.recent)
T["no fade against"]=lambda v,x:not any(fam(y.book)in("fade","fswitch") and y.rr!=x.rr for y in v.s.live)
T["dc12 live"]=lambda v,x:"dc12" in v.lf(x.rr)
T["dc12 not against"]=lambda v,x:"dc12" not in v.lf(opp(x.rr))
T["ftprem live"]=lambda v,x:"spot_ft_prem10" in v.lf(x.rr)
T["day bias"]=lambda v,x:sum(1 if y.rr==x.rr else -1 for y in v.s.done)>0
T["not divided"]=lambda v,x:abs(v.net(x.rr))>=2
T["divided"]=lambda v,x:abs(v.net(x.rr))<=1
T["second call"]=lambda v,x:fam(x.book) in v.rf(x.rr)
T["first call"]=lambda v,x:fam(x.book) not in v.rf(x.rr)
T["sisters split"]=lambda v,x:not any(y.rr!=x.rr for y in v.s.sigs)
J=("pull","break","mom","t28","level","thrust")
T["jury3"]=lambda v,x:sum(f in v.lf(x.rr) for f in J)>=3
T["jury2 net"]=lambda v,x:sum(f in v.lf(x.rr) for f in J)-sum(f in v.lf(opp(x.rr)) for f in J)>=2
T["chooser against"]=lambda v,x:"chooser" not in v.lf(x.rr)
T["not at vote peak"]=lambda v,x:len(v.lf(x.rr))<6
T["crowd against 0"]=lambda v,x:v.crowd(x.rr)<=0
def esc(k):
    return lambda v,x:v.net(x.rr)>=k+sum(m.book==LEAD and m.r<=0 for m in v.s.mine)
T["escalate2"]=esc(2);T["escalate3"]=esc(3)
import os
for n,g in T.items():
    add("S "+n,"",panel(*PAIR,(LEAD,g,"own"))); 
    if "esc" not in n: add("G "+n,"",panel(*both(g)))
