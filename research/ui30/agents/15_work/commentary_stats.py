import json,collections as C
for day in('2026-12-23','2026-12-24'):
    r=[json.loads(l) for l in open(f'data/paper/commentary_{day}.jsonl',encoding='utf-8')]
    print('=====',day,len(r),C.Counter(x['kind'] for x in r).most_common())
    by=C.defaultdict(list)
    for x in r: by[x.get('trade_id')].append(x)
    for tid,xs in by.items():
        v=[x for x in xs if x['kind']=='verdict']; it=[x for x in xs if x.get('text')]
        w=[len(x['text'].split()) for x in it]
        ts=[x['t'] for x in it]
        print(tid,xs[0].get('time'),'verdicts',C.Counter(x['level'] for x in v),'remarks',len(it),'tones',dict(C.Counter(x['tone'] for x in it)),
          'words avg/max',round(sum(w)/max(1,len(w)),1),max(w or [0]),'span min',round((ts[-1]-ts[0])/60,1) if ts else 0,
          'cards',[x['kind'] for x in xs if 'card' in x['kind'] or x['kind']=='review'])
