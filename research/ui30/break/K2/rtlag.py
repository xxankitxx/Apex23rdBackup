# how far the page's own clock (the last publication drawn) is behind the session time, per tab, over the run
import json,sys
P="D:/ApexOptions/research/ui30/break/K2/logs/"
def hms(t): t=int(t+19800)%86400; return f"{t//3600:02d}:{t//60%60:02d}:{t%60:02d}"
for n in sys.argv[1:]:
    print("==",n); worst={}
    for l in open(P+n+".jsonl",encoding="utf-8"):
        d=json.loads(l)
        if "act" in d: print("  ",d["act"],"at",round(d["at"],1),"session",hms(d["t"]) if d["t"] else None); continue
        for e in d.get("fr",[]):
            if e[1]=="clock" and e[2]:
                p=e[2].split(":")
                if len(p)<3: continue
                h,m,s=p; lag=(e[0]+19800)%86400-(int(h)*3600+int(m)*60+int(s)); worst.setdefault(d["tab"],[]).append((round(lag,1),e[2]))
    for k,v in worst.items(): v2=sorted(v,reverse=True); print("   ",k,"clock changes",len(v),"worst lag",v2[:6],"median",sorted(x[0] for x in v)[len(v)//2])
