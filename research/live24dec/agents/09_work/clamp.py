import json
from statistics import median
# Q1: is the clock bimodal (floor ~400 MHz vs fast)? Q2: when clamped, did demand (busy*MHz) rise? Q3: when did state flip, on which power?
for d in ("2026-12-23","2026-12-24"):
    H=[json.loads(l) for l in open(f"data/logs/host_perf_{d}.jsonl")]
    H=[h for h in H if "09:15"<=h["last_ist"][11:16]<="15:29"]
    P={}
    for l in open(f"data/logs/perf_{d}.jsonl"):
        r=json.loads(l);P[r["wall"][11:16]]=r
    bins={}
    seq=[]
    for h in H:
        t=h["last_ist"][11:16];m=h["metrics"];f=m["actual_mhz"];b=m["busy_pct"]["median"]
        if f["median"] is None or b is None: continue
        s="clamp<600" if f["median"]<600 else "mid600-1200" if f["median"]<1200 else "fast>1200"
        pw="ac" if h["power"]["ac"]>h["power"]["battery"] else "bat"
        bins.setdefault((s,pw),[]).append((f["min"],f["median"],f["max"],b,b*f["median"]/100,P.get(t,{}).get("p50"),P.get(t,{}).get("p95")))
        seq.append((t,s[0],pw,f["min"],f["median"],f["max"]))
    print(d)
    for k,v in sorted(bins.items()):
        c=lambda i:median([x[i] for x in v if x[i] is not None])
        print(k,len(v),"min/med/max MHz %.0f %.0f %.0f busy %.0f work %.0f p50 %.1f p95 %.1f"%tuple(c(i) for i in range(7)), "lowest %.0f"%min(x[0] for x in v))
    # runs
    st=None
    for t,s,pw,a,b,c in seq:
        if (s,pw)!=st: print(end=f" {t}{s}{'' if pw=='ac' else '*'}")
        st=(s,pw)
    print("\n(* = battery; c clamp, m mid, f fast)")
