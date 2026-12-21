import json, numpy as np
from akit import *
G=BK.g_rule(60,30)
def rule(day,trig,m,t,closed,ctx):
    msg=G(day,trig,m,t,closed,ctx)
    if msg: return msg
    b=m["book"]
    if "c20_9" in b:
        f=BK.FE.get((day,b,round(float(t["t_in"]))))
        if f and f["iv"]<BK.THR: return "B: iv under 14.53"
out={}
for name in ("conductor_sl","conductor_g3","conductor_f4","conductor_c9s"):
    pol=dict(R.ACCTS)[name]; b,_=R.run(None,policy=pol); g,ref=R.run(rule,policy=pol)
    big=[r for r in ref if r["ret_pct"]>=15]; lg=lambda ts: sum(np.log(float(t["exit"])/float(t["entry"])) for t in ts)
    worst=sorted(((round(float(np.exp(lg(g[d])-lg(b[d]))),2),d) for d in DAYS))[:3]
    print(name,pol,"| refused wins of 15 %+:",[(r["day"],r["time"],r["book"],r["ret_pct"],r["rule"][:25]) for r in big],"| worst days (BG/base that day):",worst)
    out[name]={"big_refused":big,"worst_days":worst}
json.dump(out,open("s6b_big_refused.json","w"),indent=1,default=str)
