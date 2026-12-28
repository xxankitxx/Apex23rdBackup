import json
from statistics import median,correlation
# Growth check: at equal clock, did the step get longer later in the day? cycles = p50 ms * MHz/1000, by hour, within clock bands
for d in("2026-12-23","2026-12-24"):
    H={}
    for l in open(f"data/logs/host_perf_{d}.jsonl"):
        r=json.loads(l);H[r["last_ist"][11:16]]=r["metrics"]["actual_mhz"]["median"]
    R=[]
    for l in open(f"data/logs/perf_{d}.jsonl"):
        r=json.loads(l);t=r["wall"][11:16]
        if "09:15"<=t<="15:29" and H.get(t): R.append((int(t[:2])*60+int(t[3:]),H[t],r["p50"],r["ph"].get("step:books",[0])[0]))
    print(d,"corr(clock, step) %.2f"%correlation([a[1] for a in R],[a[2] for a in R],method="ranked"))
    for nm,lo,hi in(("clamp",0,600),("fast",1200,9999)):
        print(nm,[(h,len(x),round(median(a[2] for a in x),1),"MHz %.0f"%median(a[1] for a in x),"books %.1f"%median(a[3] for a in x)) for h in range(9,16) if len(x:=[a for a in R if lo<=a[1]<hi and a[0]//60==h])>4])
