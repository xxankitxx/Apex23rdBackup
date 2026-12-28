import json
from collections import Counter
for d in ('23','24'):
    C=Counter()
    for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf8'):
        if '"trade":null' in l[:1400] and '"votes"' not in l: continue
        r=json.loads(l)
        if r['trade'] is None or r['halted'] or not r.get('votes'): continue
        q=r['detail'][2]; f=r['votes'][2] or {}
        if not q[1]>0: C['row dead']+=1; continue
        C['live']+=1
        if abs(q[3] or 0)<.05: C['row ~0']+=1
        if q[1]>=.99 and abs(q[3] or 0)<.05: C['row ~0 full cover']+=1
        k=(f.get('own_class'),bool(f.get('own_volume')))
        C[k]+=1
        s=r['reading']
        if f.get('exit_verdict')=='unknown':
            C['exit unknown']+=1
            if s[2] is not None: C['exit unknown while score shown']+=1
            C['src '+str(f.get('exit_source'))]+=1
        if f.get('exit_verdict')=='sweep' and f.get('walk_cost') is not None: C['walkRs']+=f['walk_cost'];C['walkN']+=1
    print(d,dict(C))
