"""Rule fixed for plainness, not fitted: a reading over +0.05 is FOR, under -0.05 AGAINST, else silent.
FOR - AGAINST >= 2 -> MOSTLY FOR; <= -2 -> MOSTLY AGAINST; else SPLIT; under 3 speaking -> NO READING.
Shown beside the present badge for the four live trades of 24 Dec."""
import json
S={}
for l in open("data/evidence/2026-12-24.jsonl",encoding="utf-8"):
    r=json.loads(l)
    for k,v in r.get("stages") or []: S[k]=v
C="evidence forecast conditions sidenow books sidewatch premium desks lab".split()
for k,v in S.items():
    for st in("fill","decision","close"):
        c=(v.get(st) or {}).get("call")
        if not c: print(k[20:40],st,"no saved call");continue
        f=sum((c["x"][i] or 0)>.05 for i in C);a=sum((c["x"][i] or 0)<-.05 for i in C)
        b="NO READING" if f+a<3 else "MOSTLY FOR" if f-a>=2 else "MOSTLY AGAINST" if a-f>=2 else "SPLIT"
        print(k[20:40],st,"now:",c["b"],c["total"],f"{c['n']} of {c['of']}","| new:",b,f"{f} for {a} against {9-f-a} silent")
