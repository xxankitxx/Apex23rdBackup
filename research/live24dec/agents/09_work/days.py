import json,glob,bisect,collections
from datetime import datetime as D
from statistics import median
# Proxy: a minute is "slow" when the engine's middle step >= T ms. Calibrate T on 23-24 Dec against clock<600 MHz, then split all days by charger/battery.
ev=[]
for l in open("research/live24dec/agents/09_work/power_events.txt",encoding="utf-8-sig"):
    t,i,p=l.strip().split(",",2)
    if i=="105": a,c,f=p.split("|"); ev.append((D.fromisoformat(t).timestamp(),a=="True",int(c)))
T=[e[0] for e in ev]
def pw(ts):
    i=bisect.bisect_right(T,ts)-1
    return (ev[i][1],(ts-ev[i][0])/60) if i>=0 else (None,None)
fl=collections.Counter(); 
for a,b in zip(ev,ev[1:]):
    if a[1] is False and b[1] and b[0]-a[0]<=5: fl[D.fromtimestamp(a[0]).date().isoformat()]+=1
print("charger drop-outs of 5 s or less, by day:",dict(fl)," total",sum(fl.values()))
rows=[];cal=[]
host={}
for d in("2026-12-23","2026-12-24"):
    for l in open(f"data/logs/host_perf_{d}.jsonl"):
        r=json.loads(l);host[r["last_ist"][:16]]=r["metrics"]["actual_mhz"]["median"]
for f in sorted(glob.glob("data/logs/perf_2026-*.jsonl")):
    day=f[-16:-6];rs=[]
    for l in open(f):
        r=json.loads(l);w=r["wall"]
        if w[:10]!=day or not "09:15"<=w[11:16]<="15:29" or r["n"]<100: continue
        ts=D.fromisoformat(w).timestamp();ac,m=pw(ts-30);rs.append((ts,r["p50"],r["p95"],r["max"],r["over300"],r["over1000"],ac,m))
        h=host.get(w[:10]+"T"+w[11:16])
        if h: cal.append((r["p50"],h))
    rows.append((day,rs))
for t in(15,20,25):
    tp=sum(p>=t and h<600 for p,h in cal);fp=sum(p>=t and h>=600 for p,h in cal);fn=sum(p<t and h<600 for p,h in cal);print("T",t,"slow&low clock",tp,"slow but clock ok",fp,"low clock not slow",fn,"both fine",len(cal)-tp-fp-fn)
print("day        min  slow% | AC min slow% p50 | BAT min slow% p50 | first slow | over300 over1s")
tot=[0]*4
for day,rs in rows:
    A=[r for r in rs if r[6]];B=[r for r in rs if r[6] is False]
    s=lambda X:100*sum(r[1]>=20 for r in X)/len(X) if X else float('nan'); q=lambda X:median(r[1] for r in X) if X else float('nan')
    fs=next((D.fromtimestamp(r[0]).strftime("%H:%M") for r in rs if r[1]>=20),"-")
    tot[0]+=len(A);tot[1]+=sum(r[1]>=20 for r in A);tot[2]+=len(B);tot[3]+=sum(r[1]>=20 for r in B)
    print(day,len(rs),"%4.0f | %3d %4.0f %5.1f | %3d %4.0f %5.1f | %s | %d %d"%(s(rs),len(A),s(A),q(A),len(B),s(B),q(B),fs,sum(r[4] for r in rs),sum(r[5] for r in rs)))
print("all: AC",tot[0],"min, slow",tot[1],"| battery",tot[2],"min, slow",tot[3])
# paired: 20 min before and after each true switch in session
print("switches in session (median p50 20 min before -> min 5-25 after)")
for i,(t,a,c) in enumerate(ev):
    if (i and t-T[i-1]<300) or (i+1<len(T) and T[i+1]-t<1500): continue
    if a==ev[i-1][1]: continue
    d=D.fromtimestamp(t).date().isoformat()
    X=dict(rows).get(d)
    if not X: continue
    b=[r[1] for r in X if t-1200<=r[0]<t];z=[r[1] for r in X if t+300<=r[0]<t+1500]
    if len(b)>9 and len(z)>9: print(D.fromtimestamp(t).strftime("%m-%d %H:%M"),"charger IN " if a else "charger OUT","%.1f -> %.1f"%(median(b),median(z)),"battery %d%%"%(100*c/24000))
