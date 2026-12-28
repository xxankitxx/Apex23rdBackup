# agent 07: recount of the recorded option level breaks, own code
import hdr; from hdr import *
fs=sorted(glob.glob(R+"data/paper/strikes_2026-*.jsonl"))
n=0;orn=0;ore=0;rep=0;day_rep=0;min915=0;bad=0
per={};labs=collections.Counter()
seen_all=0
for f in fs:
    day=f[-16:-6]; k=0; seen=set(); seen2={}
    for line in open(f,encoding="utf-8"):
        try: r=json.loads(line)
        except Exception: bad+=1; continue
        k+=1; labs[(r["label"],r["dir"])]+=1
        t=r["time"]
        if r["label"] in("OR high","OR low"):
            orn+=1
            if t<"09:30:00":
                ore+=1
                if t[:5]=="09:15": min915+=1
        a=(round(r["t"],3),r["key"],r["dir"],r["level"])
        b=(r["key"],r["dir"],r["level"])
        if a in seen: rep+=1
        else:
            if b in seen2: day_rep+=1
        seen.add(a); seen2[b]=1
    per[day]=k; n+=k
print("files",len(fs),"records",n,"bad",bad,"dates with records",sum(v>0 for v in per.values()),min(per),max(per))
print("OR",orn,"before 09:30",ore,round(100*ore/orn,1),"in 09:15",min915)
print("same time/contract/side/price as earlier",rep,"same price and side later in day",day_rep)
for k,v in labs.most_common(): print(k,v)
r24=[json.loads(x) for x in open(R+"data/paper/strikes_2026-12-24.jsonl",encoding="utf-8")]
for r in r24[:6]: print(r)
print("24 Dec",len(r24), "11-23 25800 PE growing:")
c=collections.Counter()
for f in fs:
    for line in open(f,encoding="utf-8"):
        r=json.loads(line)
        if r["label"] in("OR high","OR low") and r["time"]<"09:30:00": c[(f[-16:-6],r["key"],r["dir"])]+=1
v=sorted(c.values()); print("contract-sides",len(v),"median",v[len(v)//2],"max",c.most_common(2))
