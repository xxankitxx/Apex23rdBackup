import json
from collections import Counter
for d in ('23','24'):
    keys=Counter(); held=0; shown=0
    for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf8'):
        r=json.loads(l)
        for k in r: keys[k]+=1
        if r.get('trade'):
            held+=1
            if held==400: print(json.dumps(r)[:7000])
    print(d,held,keys)
