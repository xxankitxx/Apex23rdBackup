from mech import *
from lab import ev
from b1 import rvrise
from b5 import an
I=[]
def T_(n,f,b=PAIR,ex="own",g=False): I.append((n,P(f,b,ex,g)))
def combo(k,e,ld=L): return an(rvrise(k),lambda s,c,x:lo(x,"er60",e) if x.book==ld else x.f["regime"] not in("RANGE","EXHAUSTION"))
for k in (.6,.7,.75,.8,.85,.9): T_(f"combo k{k} er.12",combo(k,.12),PAL)
for e in (.06,.09,.15,.2): T_(f"combo k.8 er{e}",combo(.8,e),PAL)
for ld in ("c20_9y","c20_9x","c20_9v","c20_9t","c20_9h","ts_c20_9y",E,T,Q,"ch_break","spot_dual"): T_(f"combo leader={ld}",combo(.8,.12,ld),(A,O,ld))
T_("combo leader first",combo(.8,.12),(L,A,O))
T_("combo +E",combo(.8,.12),(A,O,L,E))
T_("combo NR on all",an(rvrise(.8),lambda s,c,x:x.f["regime"] not in("RANGE","EXHAUSTION") and (x.book!=L or lo(x,"er60",.12))),PAL)
def rel(m,k):
    def f(s,c,x):
        v=c.last("rv",s.t,m); return len(v)<20 or v[-1]>=k*med(v)
    return an(f,lambda s,c,x:lo(x,"er60",.12) if x.book==L else x.f["regime"] not in("RANGE","EXHAUSTION"))
for m in (60,120): T_(f"combo med over {m}m",rel(m,.8),PAL)
for ex in ("sell +20","sell +30","stop -10","after +10 keep +3"): T_("combo exit "+ex,combo(.8,.12),PAL,ex)
ev(I)
