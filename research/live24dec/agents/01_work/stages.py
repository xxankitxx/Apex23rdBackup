import json,sys
sys.stdout.reconfigure(encoding="utf-8")
for d in ("2026-12-23","2026-12-24"):
    last={}
    n=0;graded=0
    for l in open(f"data/evidence/{d}.jsonl",encoding="utf-8"):
        r=json.loads(l)
        if r.get("stages"):
            for k,v in (r["stages"].items() if isinstance(r["stages"],dict) else r["stages"]): last[k]=v
    print("==",d,len(last))
    for k,v in last.items():
        print(k)
        for st,x in v.items():
            if isinstance(x,dict): print("  ",st,x.get("clock"),"call",json.dumps(x.get("call")),"net",x.get("net"),"cov",x.get("coverage"),x.get("grade"),x.get("note"),x.get("reason"))
