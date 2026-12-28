import json,glob,collections
from datetime import datetime as D
from statistics import median
# days.py wrongly carried "battery" across a restart (3, 9, 24 Dec). Here power is unknown after a boot (event 12) until the next event 105;
# 23-24 Dec use the recorder's own power reading. Then: share of slow minutes (p50>=20 ms) by minutes since the last switch.
ev=[]
for l in open("power_events.txt",encoding="utf-8-sig"):
    t,i,p=l.strip().split(",",2)
    if i=="105": ev.append((D.fromisoformat(t).timestamp(),p.split("|")[0]=="True"))
    if i=="12": ev.append((D.fromisoformat(t).timestamp(),None))
ev.sort()
run=[]  # collapse drop-outs under 10 s
for i,(t,s) in enumerate(ev):
    if s is not None and i+1<len(ev) and ev[i+1][0]-t<10 and ev[i+1][1] is not None: continue
    if run and run[-1][1]==s: continue
    run.append((t,s))
def pw(ts):
    r=None
    for t,s in run:
        if t<=ts: r=(s,(ts-t)/60)
        else: break
    return r or (None,0)
R="D:/ApexOptions/data/logs/"
hp={}
for f in glob.glob(R+"host_perf_*.jsonl"):
    for l in open(f):
        r=json.loads(l);hp[r["last_ist"][:16]]=r["power"]["ac"]>r["power"]["battery"]
A=collections.defaultdict(list);byday=collections.defaultdict(lambda:[0,0,0,0,0]);steps=collections.defaultdict(list)
for f in sorted(glob.glob(R+"perf_2026-*.jsonl")):
    day=f[-16:-6]
    for l in open(f):
        r=json.loads(l);w=r["wall"]
        if w[:10]!=day or not "09:15"<=w[11:16]<="15:29" or r["n"]<100: continue
        ts=D.fromisoformat(w).timestamp()-30;s,m=pw(ts);k=w[:10]+"T"+w[11:16]
        if k in hp and hp[k]!=s: s,m=hp[k],-1
        slow=r["p50"]>=20
        A[(s,"unk" if m<0 else "0-10" if m<10 else "10-30" if m<30 else "30-60" if m<60 else "60+")].append(slow)
        b=byday[day]; j={True:0,False:2,None:4}[s]; b[j]+=1
        if j<4: b[j+1]+=slow
        steps[s].append(r["p50"])
        if r["over1000"]and day>="2026-12-23": print("step over 1 s",w,r["max"],r["over1000"])
print("power, minutes since switch, n, slow %")
for k,v in sorted(A.items(),key=str): print(k,len(v),"%.0f%%"%(100*sum(v)/len(v)))
for s,v in steps.items(): print(s,"minutes",len(v),"median p50 %.1f"%median(v),"slow %d"%sum(x>=20 for x in v))
both=[d for d,b in byday.items() if b[0]>=20 and b[2]>=20]
print("days with 20+ min of each:",len(both),"slower share on charger in",sum(byday[d][1]/byday[d][0]>byday[d][3]/byday[d][2] for d in both))
for d,b in byday.items(): print(d,"AC %d slow %d | BAT %d slow %d | unknown %d"%tuple(b))
