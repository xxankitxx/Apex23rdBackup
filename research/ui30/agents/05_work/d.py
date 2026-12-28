import json,collections
seen=set()
for l in open('data/evidence/2026-12-24.jsonl',encoding='utf8'):
    if '"call"' not in l: continue
    r=json.loads(l)
    for s in r.get('stages') or []:
        for k,v in (s[1] or {}).items():
            if isinstance(v,dict) and v.get('call'):
                q=(s[0][:45],k,json.dumps(v['call']))
                if q not in seen: seen.add(q); print(q, v.get('clock'))
d=json.load(open('data/paper/2026-12-24.json',encoding='utf8'))
print(type(d), list(d)[:20] if isinstance(d,dict) else len(d))
