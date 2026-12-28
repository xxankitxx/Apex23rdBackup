import json,collections
for d in ('2026-12-23','2026-12-24'):
    R=[json.loads(l) for l in open(f'data/paper/ideas_{d}.jsonl',encoding='utf8')]
    if d.endswith('24'): print(list(R[5].items())[:14])
    st=collections.defaultdict(list)
    for r in R:
        k=r.get('id') or r.get('key') or r.get('name') or r.get('i'); st[k].append(r)
    print(d,len(R),len(st))
    for k,v in sorted(st.items(),key=str):
        off=[x for x in v if x.get('off') or x.get('state')=='OFF']
        print('  ',k,len(v),'off',len(off), collections.Counter(str(x.get('off'))[:70] for x in off).most_common(2),'states',collections.Counter(str(x.get('state')) for x in v).most_common(4))
i=json.load(open('apex/static/live/indicators.json',encoding='utf8'))
print({k:(v if len(str(v))<200 else type(v).__name__) for k,v in i.items()})
off=[r for r in i['rows'] if r.get('s') is None]; print('ind not ready',len(off),[ (r.get('name'),r.get('v'),r.get('why')) for r in off][:40]); print(i['rows'][0])
m=json.load(open('apex/static/live/money_map.json',encoding='utf8')); print({k:(v if len(str(v))<200 else type(v).__name__) for k,v in m.items()})
c=json.load(open('data/evidence/current.json',encoding='utf8')); print({k:(v if len(str(v))<250 else type(v).__name__+str(len(str(v)))) for k,v in c.items()})
