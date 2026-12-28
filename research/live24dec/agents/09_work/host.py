import json,sys,collections
from statistics import median
# question: does engine step p50 track actual clock, busy, or time of day / minutes since start?
for d in ("2026-12-23","2026-12-24"):
    host={}
    for l in open(f"data/logs/host_perf_{d}.jsonl"):
        r=json.loads(l); host[r["last_ist"][11:16]]=r
    rows=[]
    for l in open(f"data/logs/perf_{d}.jsonl"):
        r=json.loads(l); t=r["wall"][11:16]
        h=host.get(t)
        if h: rows.append((t,r,h))
    print(d,len(host),len(rows))
    print("t     power  p50   p95   max  o300  MHz perf% lim% busy queue availMB hardfault")
    b=collections.defaultdict(list)
    for t,r,h in rows: b[t[:3]+("0" if t[3:]<"15" else "15" if t[3:]<"30" else "30" if t[3:]<"45" else "45").zfill(2)].append((r,h))
    for k,v in sorted(b.items()):
        m=lambda f:median([x for x in map(f,v) if x is not None] or [0])
        g=lambda n:m(lambda x:x[1]["metrics"][n]["median"])
        ac=sum(x[1]["power"]["ac"] for x in v);ba=sum(x[1]["power"]["battery"] for x in v)
        print(k,f"ac{ac:4d} b{ba:4d} {m(lambda x:x[0]['p50']):6.1f}{m(lambda x:x[0]['p95']):7.1f}{max(x[0]['max'] for x in v):7.0f}{sum(x[0]['over300'] for x in v):5d} {g('actual_mhz'):6.0f}{g('perf_pct'):6.0f}{g('limit_pct'):5.0f}{g('busy_pct'):6.0f}{g('queue'):5.0f}{g('available_mb'):7.0f}{g('pages_input_s'):7.0f} n={m(lambda x:x[0]['n']):.0f}")
