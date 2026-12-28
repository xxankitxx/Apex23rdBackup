import json,collections
R=[json.loads(l) for l in open('data/paper/readings_2026-12-24.jsonl',encoding='utf8')]
print(len(R),R[0]['t'],R[-1]['t'])
for k in ('forecast','watch','premium','lab','held'):
    miss=[r['t'] for r in R if r.get(k) is None]; print(k,'null',len(miss),miss[:12],miss[-12:])
print({k:collections.Counter(type(r.get(k)).__name__ for r in R) for k in R[0]})
print(R[100]);
print(collections.Counter(str(r['now'].get('score')) for r in R))
labs=[r['lab'] for r in R if r['lab']]; print(labs[:2], labs[-1:])
print('lab null hours',collections.Counter(r['t'][:4] for r in R if r['lab'] is None))
P=[json.loads(l) for l in open('data/logs/perf_2026-12-24.jsonl',encoding='utf8')]
print(len(P),list(P[100].keys())); print({k:P[100][k] for k in list(P[100])[:12]})
