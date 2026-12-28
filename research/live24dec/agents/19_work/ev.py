import json,sys,collections
def shape(o,p='',d=0):
    if d>4:return
    if isinstance(o,dict):
        for k,v in o.items():
            print(p+k,type(v).__name__,str(v)[:90] if not isinstance(v,(dict,list)) else len(v)); shape(v,p+k+'.',d+1)
    elif isinstance(o,list) and o: shape(o[0],p+'[0].',d+1) if isinstance(o[0],dict) else print(p,str(o)[:100])
with open('D:/ApexOptions/data/evidence/2026-12-24.jsonl',encoding='utf8') as f:
    for i,l in enumerate(f):
        if i==9000: print(len(l)); shape(json.loads(l)); break
