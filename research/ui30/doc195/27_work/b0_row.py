import hdr; from hdr import *
f=R+"data/evidence/2026-12-24.jsonl"; n=0
with open(f,"rb") as h:
    for i,line in enumerate(h):
        if i in(5000,5001,9000):
            r=json.loads(line); print(i,len(line),list(r.keys()))
            if i!=5001:
                print({k:(v if len(str(v))<400 else str(v)[:400]) for k,v in r.items()})
        if i>9000: break
