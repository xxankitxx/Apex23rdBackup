import json,collections
from datetime import datetime as D
from statistics import median
host={}
for l in open("D:/ApexOptions/data/logs/host_perf_2026-12-24.jsonl"):
    r=json.loads(l);host[r["last_ist"][11:16]]=r["metrics"]["actual_mhz"]["median"]
d=json.load(open("D:/ApexOptions/data/paper/2026-12-24.json"));g=collections.defaultdict(dict);seen=set()
for n,b in d.items():
    for t in (b.get("trades") or []) if isinstance(b,dict) else []:
        for a,dl,tt,age in(("in","fill_delay_s","trigger_t","trade_age_in"),("out","exit_fill_delay_s","exit_trigger_t","trade_age_out")):
            if t.get(tt):
                s=D.fromtimestamp(t[tt]);h=host.get(s.strftime("%H:%M"))
                if h and t.get(age) is not None: g["clamp" if h<600 else "mid" if h<1200 else "fast"][(a,t["key"],round(t[tt],1))]=t[age]
                if (t.get(dl) or 0)>1.5: print(n,a,s.time(),t[dl],t.get("late_entry"),t.get("late_gap_s"))
for k,v in g.items(): x=sorted(v.values());print("age of last trade at fill",k,len(x),"median %.2f p90 %.2f"%(median(x),x[int(.9*len(x))]))
