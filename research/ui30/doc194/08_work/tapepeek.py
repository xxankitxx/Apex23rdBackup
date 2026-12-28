import gzip,json,itertools
from collections import Counter
f=gzip.open('D:/ApexOptions/data/ticks/2026-12-24.jsonl.gz','rt',encoding='utf8')
seen={}
C=Counter()
for i,l in enumerate(itertools.islice(f,150000)):
    try:r=json.loads(l)
    except Exception: continue
    k=(type(r).__name__, r.get('t') if isinstance(r,dict) and isinstance(r.get('t'),str) else r.get('type') if isinstance(r,dict) else (r[0] if isinstance(r[0],str) else len(r)), str(r.get('mode')) if isinstance(r,dict) else '')
    C[k]+=1
    if k not in seen: seen[k]=l[:700]
print(C.most_common(12))
for k,v in list(seen.items())[:12]: print(k,v)
print(l[:300])
