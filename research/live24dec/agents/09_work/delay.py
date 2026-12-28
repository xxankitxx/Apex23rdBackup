import json,collections,glob
from datetime import datetime as D
from statistics import median
# Q: are entry/exit fill delays (trigger->fill) longer in minutes when clock <600 MHz? all books, distinct events; then each live-account trade.
host={}
for l in open("data/logs/host_perf_2026-12-24.jsonl"):
    r=json.loads(l);host[r["last_ist"][11:16]]=r["metrics"]["actual_mhz"]["median"]
P={}
for l in open("data/logs/perf_2026-12-24.jsonl"):
    r=json.loads(l);P[r["wall"][11:16]]=(r["p50"],r["p95"],r["max"])
st=lambda t:(lambda h:None if h is None else "clamp" if h<600 else "mid" if h<1200 else "fast")(host.get(D.fromtimestamp(t).strftime("%H:%M")))
d=json.load(open("data/paper/2026-12-24.json"))
E={};X={}
for n,b in d.items():
    if not isinstance(b,dict): continue
    for t in b.get("trades") or []:
        if t.get("trigger_t") and t.get("fill_delay_s") is not None: E[(t["key"],round(t["trigger_t"],1))]=(st(t["trigger_t"]),t["fill_delay_s"],t.get("entry"),t.get("trigger_ltp"))
        if t.get("exit_trigger_t") and t.get("exit_fill_delay_s") is not None: X[(t["key"],round(t["exit_trigger_t"],1))]=(st(t["exit_trigger_t"]),t["exit_fill_delay_s"],t.get("exit"),t.get("exit_trigger_px"))
for nm,S in(("entry",E),("exit",X)):
    print(nm,"distinct key+trigger",len(S))
    g=collections.defaultdict(list)
    for v in S.values(): g[v[0]].append(v)
    for k,v in g.items():
        x=sorted(a[1] for a in v);m=[100*(a[2]/a[3]-1) for a in v if a[2] and a[3]]
        print("  ",k,len(x),"median %.2f p90 %.2f max %.2f"%(median(x),x[int(.9*len(x))],x[-1]),"over2s",sum(a>2 for a in x),"price move mean %% %.2f"%(sum(m)/max(1,len(m))))
print("live account")
for t in d["conductor"]["trades"]:
    i,o=t["time_in"][:5],t["time_out"][:5]
    print(t["time_in"],"clock %.0f"%host.get(i,0),"step",P.get(i),"entry delay",t.get("fill_delay_s"),"px",t.get("trigger_ltp"),"->",t["entry"],"| out",t["time_out"],"clock %.0f"%host.get(o,0),P.get(o),"delay",t.get("exit_fill_delay_s"),t.get("exit_trigger_px"),"->",t["exit"],t["qty"],t.get("net_rs"),t.get("reason","")[:40])
c=collections.Counter()
for f in glob.glob("data/paper/*2026-12-24.jsonl"):
    for l in open(f,encoding="utf-8"):
        if "lapse" in l:
            r=json.loads(l); 
            if any(isinstance(v,str) and "lapse" in v for v in r.values()):
                c[f[11:-17]]+=1
                if f.endswith("conductor_2026-12-24.jsonl") or sum(c.values())<=3: print(f[11:],l[:500])
print("lapse lines",dict(c))
