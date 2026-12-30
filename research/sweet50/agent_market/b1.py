from mech import *
from lab import ev
import mech
R=lambda *z:(lambda s,c,x:x.f["regime"] not in z)
I=[]
def T_(n,f,b=PAIR,ex="own",g=False): I.append((n,P(f,b,ex,g)))
NR=R("RANGE","EXHAUSTION")
T_("noRange",R("RANGE")); T_("noExh",R("EXHAUSTION")); T_("noRE A,O,E top?",NR,(A,O,"c20_9v")); 
# split gates
T_("orb wakes rng>=.77, pb free",lambda s,c,x:x.book!=O or hi(x,"range_vs_norm",.77))
T_("orb breadth>=.8, pb <=.5",lambda s,c,x:hi(x,"breadth_dir",.8) if x.book==O else True)
T_("orb rv>=11",lambda s,c,x:x.book!=O or hi(x,"rv15_spot",11))
T_("pb mv300 band",lambda s,c,x:x.book!=A or (x.f["mv300"] is not None and x.f["mv300"]<=-10))
T_("orb mv300>=15",lambda s,c,x:x.book!=O or hi(x,"mv300",15))
T_("calm rest: rng<=1.4 PAL + er",lambda s,c,x:lo(x,"range_vs_norm",1.4),PAL)
T_("coiled leader er<.12 else pair",lambda s,c,x:x.book!=L or lo(x,"er60",.12),PAL)
T_("coiled leader er<.08 else pair",lambda s,c,x:x.book!=L or lo(x,"er60",.08),PAL)
T_("coiled leader er<.16 else pair",lambda s,c,x:x.book!=L or lo(x,"er60",.16),PAL)
def map1(s,c):
    r=c.h[-1]["reg"]; return {"WARMING":(A,E),"UNCERTAIN":(A,T,E),"COMPRESSION":(A,O,Q),"DIRECTIONAL":(A,O),"RANGE":(),"EXHAUSTION":(),"BREAKOUT":(O,E)}.get(r,())
T_("map regime",lambda s,c,x:True,map1)
def map2(s,c):
    v=c.h[-1]["vix"]; return (Q,L,O) if v is not None and v<15.5 else (A,O)
T_("vix map low sq/L",lambda s,c,x:True,map2)
def vixside(s,c,x):
    v=[z["vix"] for z in c.h if z["vix"]]; return not v or (v[-1]<=v[0])==up(x)
T_("vix day drift picks side",vixside); T_("vix day drift PAL",vixside,PAL)
def vix30(s,c,x):
    v=c.last("vix",s.t,30); return len(v)<5 or not((v[-1]>v[0]+.05 and up(x)) or (v[-1]<v[0]-.05 and not up(x)))
T_("vix 30m against refuses",vix30); T_("vix30 PAL",vix30,PAL)
def held(m):
    def f(s,c,x):
        r=c.last("reg",s.t,m); return len(set(r))<=1
    return f
for m in (5,10,20): T_(f"regime held {m}",held(m)); 
T_("regime held 10 PAL",held(10),PAL)
def fresh(m):
    def f(s,c,x): return len(set(c.last("reg",s.t,m)))>1 or s.min<30
    return f
T_("regime just changed 20",fresh(20)); T_("just changed 20 PAL",fresh(20),PAL)
def flick(n):
    def f(s,c,x):
        r=c.last("reg",s.t,60); return sum(a!=b for a,b in zip(r,r[1:]))<=n
    return f
for n in (2,4,8): T_(f"flicker<= {n}",flick(n)); T_(f"flicker<={n} PAL",flick(n),PAL)
def brdelta(m,d):
    def f(s,c,x):
        v=c.last("br",s.t,m); 
        if len(v)<3: return True
        return (v[-1]-v[0])*(1 if up(x) else -1)>=d
    return f
for d in (-.1,0,.1): T_(f"breadth 20m moving with {d}",brdelta(20,d)); T_(f"breadth 20 {d} PAL",brdelta(20,d),PAL)
T_("breadth 20m leader only gate",lambda s,c,x:x.book!=L or brdelta(20,.1)(s,c,x),PAL)
def rvrise(k):
    def f(s,c,x):
        v=c.last("rv",s.t,400); return len(v)<20 or v[-1]>=k*med(v)
    return f
for k in (.8,.9,1): T_(f"rv >= {k} day median",rvrise(k)); T_(f"rv>={k} med PAL",rvrise(k),PAL)
def shock(k):
    def f(s,c,x):
        v=c.last("rv",s.t,400); return len(v)<20 or v[-1]<=k*med(v)
    return f
for k in (1.2,1.5): T_(f"rv <= {k} med",shock(k)); T_(f"rv<={k} PAL",shock(k),PAL)
if __name__=="__main__": ev(I)
