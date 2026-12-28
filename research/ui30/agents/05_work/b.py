import json,re,collections
E=[json.loads(l) for l in open('data/evidence/2026-12-24.jsonl',encoding='utf8')]
T=[r for r in E if r['trade']]
trs=collections.OrderedDict()
for r in T: trs.setdefault((r['trade'][0],r['trade'][3],r['trade'][1]),[]).append(r)
for k,v in trs.items(): print(k,len(v),v[-1]['at']-v[0]['at'])
st=[r for r in T if r.get('stages')]
for r in st: print(json.dumps(r['stages'])[:900]); print()
for r in T:
    if r.get('peers'): print('PEERS',json.dumps(r['peers'])[:900]);break
print(json.dumps(T[2000].get('heldExit'))[:400]); print(json.dumps(T[2000].get('entry'))[:600]);print(json.dumps(T[2000].get('dials')));print(json.dumps(T[2000].get('supplemental'))[:500])
R=[json.loads(l) for l in open('data/paper/readings_2026-12-24.jsonl',encoding='utf8')]
print(collections.Counter((r.get('lab') or '')[:70] for r in R if r.get('held')))
print(collections.Counter(tuple((r.get('held')or{}).get('win_chance',{}).keys()) for r in R if r.get('held')).most_common(2))
