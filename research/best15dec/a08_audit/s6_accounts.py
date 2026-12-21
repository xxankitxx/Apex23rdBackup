"""B + G on every conductor account reachable through r3kit. Leader = any c20_9 book; the B line stays 14.53."""
import json, time, numpy as np
from akit import *
G=BK.g_rule(60,30); t0=time.time()
def rule(day,trig,m,t,closed,ctx):
    msg=G(day,trig,m,t,closed,ctx)
    if msg: return msg
    b=m["book"]
    if "c20_9" in b:
        f=BK.FE.get((day,b,round(float(t["t_in"]))))
        if f and np.isfinite(f["iv"]) and f["iv"]<BK.THR: return "B: iv under 14.53"
    return None
def gonly(day,trig,m,t,closed,ctx): return G(day,trig,m,t,closed,ctx)
rows=[]
for name,pol in R.ACCTS:
    try:
        b,_=R.run(None,policy=pol); g,ref=R.run(rule,policy=pol); go,_=R.run(gonly,policy=pol)
    except Exception as e:
        rows.append({"account":name,"policy":pol,"error":repr(e)[:150]}); print(name,"ERR",repr(e)[:100]); continue
    c=lambda by,days=DAYS:(lambda a,k:{"end":a["end_rs"],"lost":a["lost"],"trades":a["trades"],"fall":a["deepest_fall_pct"],"costs":k["end_rs"]})(walk(by,days),walk(by,days,0.005,25e5))
    key=lambda x:(x["src"],round(float(x["t_in"]))); lg=lambda ts: sum(np.log(float(t["exit"])/float(t["entry"])) for t in ts)
    ch=[d for d in DAYS if {key(x) for x in g[d]}!={key(x) for x in b[d]}]
    r={"account":name,"policy":pol,"base":c(b),"BG":c(g),"G_only":c(go),"base_live":c(b,LIVE),"BG_live":c(g,LIVE),"base_last18":c(b,DAYS[18:]),"BG_last18":c(g,DAYS[18:]),"base_first18":c(b,DAYS[:18]),"BG_first18":c(g,DAYS[:18]),
       "refused":[sum(x["ret_pct"]<=0 for x in ref),sum(0<x["ret_pct"]<20 for x in ref),sum(x["ret_pct"]>=20 for x in ref)],"days":[int(sum(lg(g[d])>lg(b[d]) for d in ch)),int(sum(lg(g[d])<lg(b[d]) for d in ch))],
       "leader_books":sorted({x["src"] for d in DAYS for x in b[d] if "c20_9" in x["src"]})}
    rows.append(r)
    print(f"{name[:22]:22s} base {r['base']['end']/1e7:9.2f}cr L{r['base']['lost']:3d}/{r['base']['trades']:3d} | BG {r['BG']['end']/1e7:9.2f}cr L{r['BG']['lost']:3d}/{r['BG']['trades']:3d} x{r['BG']['end']/max(r['base']['end'],1):6.2f} | Gonly x{r['G_only']['end']/max(r['base']['end'],1):5.2f} | costs x{r['BG']['costs']/max(r['base']['costs'],1):5.2f} live x{r['BG_live']['end']/max(r['base_live']['end'],1):5.2f} | refused {r['refused']} days +{r['days'][0]} -{r['days'][1]} [{time.time()-t0:.0f}s]",flush=True)
    json.dump(rows,open("s6_accounts.json","w"),indent=1,default=str)
ok=[r for r in rows if "error" not in r]
x=np.array([r["BG"]["end"]/max(r["base"]["end"],1) for r in ok]); print("accounts",len(ok),"of",len(rows),"| BG money multiple: over 1 on",int((x>1).sum()),"median %.2f min %.2f max %.2f"%(np.median(x),x.min(),x.max()))
print("fewer losers on",sum(r["BG"]["lost"]<r["base"]["lost"] for r in ok),"| lower loser share on",sum(r["BG"]["lost"]/max(r["BG"]["trades"],1)<r["base"]["lost"]/max(r["base"]["trades"],1) for r in ok),"| costs better on",sum(r["BG"]["costs"]>r["base"]["costs"] for r in ok),"| live better on",sum(r["BG_live"]["end"]>r["base_live"]["end"] for r in ok),"| last18 better",sum(r["BG_last18"]["end"]>r["base_last18"]["end"] for r in ok),"first18 better",sum(r["BG_first18"]["end"]>r["base_first18"]["end"] for r in ok))
