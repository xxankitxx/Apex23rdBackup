import json
for d in ('2026-12-23','2026-12-24'):
    for l in open(f'data/evidence/{d}.jsonl','rb'):
        if b'"stages":' not in l: continue
        o=json.loads(l)
        for id,st in o['stages']:
            print(d,round(o['at']%86400+19800),id[:120]);
            for k,x in st.items(): print('   ',k,'at',x.get('at'),'lag',x.get('lag'),'age',x.get('age'),'gap',x.get('gap'),x.get('note'),json.dumps(x.get('call')))
