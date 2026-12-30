from mech import *
from lab import ev
import math
I=[]
def T_(n,f,b=PAIR,ex="own",g=False): I.append((n,P(f,b,ex,g)))
yes=lambda s,c,x:True
sg=lambda x:1 if up(x) else -1
# loss locks tied to state
def lossreg(s,c,x):
    m=[z for z in s.mine if z.r<=0]
    return not m or x.f["regime"]!=c.v.get("lr")
def track(fn,key):          # remember the state in which the account last entered
    def f(s,c,x):
        if s.mine and s.mine[-1].r<=0: c.v["bad"]=c.v.get("in")
        elif s.mine: c.v["bad"]=None; c.v["good"]=c.v.get("in")
        a=fn(s,c,x)
        if a: c.v["in"]=key(x)
        return a
    return f
kr=lambda x:x.f["regime"]; kv=lambda x:(x.rr,x.f["vwap_side_with"]); kg=lambda x:(x.f["regime"],x.f["gex_regime"])
for n,k in (("regime",kr),("vwap side",kv)):
    for b,bn in ((PAIR,""),(PAL," PAL"),(ALL," ALL")): T_(f"after loss need other {n}{bn}",track(lambda s,c,x,k=k:c.v.get("bad")!=k(x),k),b)
def sames(s,c,x):   # after loss, need more vol than at the loser
    return c.v.get("bad") is None or (x.f["rv15_spot"] or 0)>c.v["bad"]
for b,bn in ((PAIR,""),(PAL," PAL"),(ALL," ALL")): T_(f"after loss need higher rv{bn}",track(sames,lambda x:x.f["rv15_spot"] or 0),b)
for b,bn in ((PAIR,""),(PAL," PAL"),(ALL," ALL")): T_(f"after loss need other side vwap/breadth>.5{bn}",track(lambda s,c,x:c.v.get("bad") is None or bool(x.f["vwap_side_with"]),lambda x:1),b)
# crossings
def flips(key,m,n):
    def f(s,c,x):
        v=c.last(key,s.t,m); v=[z for z in v]; 
        if key=="mv": v=[z>0 for z in v]
        if key=="br": v=[z>.5 for z in v]
        return sum(a!=b for a,b in zip(v,v[1:]))<=n
    return f
for key in ("vw","mv","br"):
    for m,n in ((60,1),(60,4)):
        T_(f"{key} flips {m}m<={n}",flips(key,m,n)); T_(f"{key} flips {m}<={n} PAL",flips(key,m,n),PAL)
# range / vol
def rngcross(s,c,x):
    v=[z for z in c.last("rng",s.t,400)]; return not v or v[-1]<=1 or min(v[-30:])<1.0
T_("rng expansion fresh",rngcross); T_("rng fresh PAL",rngcross,PAL)
for q in (1.0,1.5,2.0):
    T_(f"vix/rv >= {q}",lambda s,c,x,q=q:not x.f["rv15_spot"] or x.f["vix"]/x.f["rv15_spot"]>=q); T_(f"vix/rv<={q}",lambda s,c,x,q=q:not x.f["rv15_spot"] or x.f["vix"]/x.f["rv15_spot"]<=q)
    T_(f"vix/rv>={q} PAL",lambda s,c,x,q=q:not x.f["rv15_spot"] or x.f["vix"]/x.f["rv15_spot"]>=q,PAL); T_(f"vix/rv<={q} PAL",lambda s,c,x,q=q:not x.f["rv15_spot"] or x.f["vix"]/x.f["rv15_spot"]<=q,PAL)
# spread
def sprmed(k,sgn):
    def f(s,c,x):
        v=c.last("spr",s.t,400); return len(v)<20 or x.f["spread_pct"] is None or sgn*(x.f["spread_pct"]-k*med(v))<=0
    return f
T_("spread <=1.1 day med",sprmed(1.1,1)); T_("spread <=1.1 PAL",sprmed(1.1,1),PAL); T_("spread>=.9 day med",sprmed(.9,-1)); T_("spread>=.9 PAL",sprmed(.9,-1),PAL)
for v in (.15,.18,.2): T_(f"spread>={v} PAL",lambda s,c,x,v=v:hi(x,"spread_pct",v),PAL); T_(f"spread>={v}",lambda s,c,x,v=v:hi(x,"spread_pct",v))
# prior days
def vsdays(key,sgn,k):
    def f(s,c,x):
        o=[med([z[key] for z in d if z[key] is not None]) for d in c.old[-5:]]; o=[z for z in o if z]
        return not o or x.f[{"rv":"rv15_spot","vix":"vix"}[key]] is None or sgn*(x.f[{"rv":"rv15_spot","vix":"vix"}[key]]-k*med(o))>=0
    return f
T_("rv>= .9 of 5-day",vsdays("rv",1,.9)); T_("rv>=.9 5d PAL",vsdays("rv",1,.9),PAL); T_("rv<=1.3 5d PAL",vsdays("rv",-1,1.3),PAL); T_("vix>=5d",vsdays("vix",1,1)); T_("vix<=5d",vsdays("vix",-1,1)); T_("vix<=5d PAL",vsdays("vix",-1,1),PAL)
# divergence, chase, breadth
T_("not chase day_move<=200",lambda s,c,x:lo(x,"day_move",200)); T_("not chase 150 PAL",lambda s,c,x:lo(x,"day_move",150),PAL); T_("not chase 250 PAL",lambda s,c,x:lo(x,"day_move",250),PAL)
T_("mv300 abs<=40 PAL",lambda s,c,x:x.f["mv300"] is None or abs(x.f["mv300"])<=40,PAL); T_("mv300<=25 PAL",lambda s,c,x:lo(x,"mv300",25),PAL)
def div(s,c,x): f=x.f; return f["breadth_dir"] is None or f["day_move"] is None or (f["breadth_dir"]>.5)==(f["day_move"]>0)
T_("breadth and day agree",div); T_("breadth&day agree PAL",div,PAL); T_("breadth&day disagree PAL",lambda s,c,x:x.book==O or not div(s,c,x),PAL)
T_("breadth extreme only",lambda s,c,x:x.f["breadth_dir"] is None or abs(x.f["breadth_dir"]-.5)>=.25); T_("breadth extreme PAL",lambda s,c,x:x.f["breadth_dir"] is None or abs(x.f["breadth_dir"]-.5)>=.2,PAL)
T_("gex map",yes,lambda s,c:(A,T,O) if c.h[-1]["gex"]!="MIXED" else (A,O,L)); T_("gex map2",yes,lambda s,c:(A,E,O) if c.h[-1]["gex"]!="MIXED" else (A,O)); 
if __name__=="__main__": ev(I)
