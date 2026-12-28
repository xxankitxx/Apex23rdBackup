import json,collections
R=[json.loads(l) for l in open('data/paper/readings_2026-12-24.jsonl')]
h=[r for r in R if r.get('held')]
print(len(h)); print(json.dumps(h[0])[:3000])
E=[]
for l in open('data/evidence/2026-12-24.jsonl'):
    r=json.loads(l)
    E.append(r)
t=[r for r in E if r['trade']]
print(len(t)); print(json.dumps(t[len(t)//2])[:3500]); print(collections.Counter(str(list(r.keys())) for r in t))
print(collections.Counter(r['reading'][3] for r in t)); print([ (r['trade']) for r in t[:1]])
