"""Task J step 4: the same tables with today's -10 % Opening-range stop on every day, and after-cost averages."""
import io,contextlib,os
import numpy as np
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"pair.py"),encoding="utf-8").read()
a,b=src.split('print("== is December luck?'); mid=b.split('print("== Opening range with')[1].split('print("== facts")')[0]
futdef="def fut("+mid.split("def fut(")[1].split("no8=[")[0]; reb='print("== Opening range with'+mid.split('print("== next 20')[0]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(a+reb+futdef,"x","exec"))
f=lambda t:100*(fees(q:=config.all_in_lots(1e5,t["entry"])*65,q*t["entry"],True)+fees(q,q*t["entry"]*(1+t["ab"]/100),False))/(q*t["entry"])
for nm,ts in(("apex Nov",[t for t in P if t["day"]<"2026-12"]),("apex Dec",[t for t in P if t["day"]>="2026-12"]),("orb as recorded",[t for t in T if not t["ae"]]),("orb today's stop",[t for t in T2 if not t["ae"]]),("orb today's stop to 1 Dec",[t for t in T2 if not t["ae"] and t["day"]<"2026-12-02"]),("orb 2 Dec on",[t for t in T if not t["ae"] and t["day"]>="2026-12-02"]),("pair",A)):
    x=[t["ab"]-SWEEP-f(t) for t in ts]; print(nm,len(x),"lost after cost",sum(v<0 for v in x),"mean rule",round(np.mean([t["ret"] for t in ts]),2),"mean after cost",round(np.mean(x),2),"without best",round(np.mean(sorted(x)[:-1]),2))
show("today's stop",ACC2); show("today's stop 30 Nov on",ACC2,sp); m=sorted(DAYS,key=lambda d:-dn(d,ACC2))
for k in(1,2,3,5): print("today's stop without best",k,round(1e5*prod([dn(d,ACC2) for d in m[k:]])),m[:k][-1])
for nm,ds in(("30 Nov on",sp),("30 Nov on w/o 8 Dec",[d for d in sp if d!="2026-12-08"]),("all w/o 8 Dec",[d for d in DAYS if d!="2026-12-08"])):
    print("today's stop",nm,fut(ds,ACC2)); print("   nested",fut(ds,ACC2,nested=True))
