import json,re,collections
for d in ('2026-12-23','2026-12-24'):
    P=[json.loads(l) for l in open(f'data/logs/perf_{d}.jsonl',encoding='utf8')]
    S=[p for p in P if '09:15'<=p['wall'][11:16]<='15:45']
    mx=[p['max'] for p in S]
    print(d,'minutes',len(S),'step max>1s',sum(m>1000 for m in mx),'>3s',[(p['wall'][11:16],p['max']) for p in S if p['max']>2500])
    pub=[(p['wall'][11:16],p['publication'].get('max_ms')) for p in S if (p.get('publication') or {}).get('max_ms',0)>1000]; print(' publish >1s',pub[:20],'n per min',sorted(p['publication']['n'] for p in S if p.get('publication'))[:10])
    g=[json.loads(l) for l in open(f'data/evidence/{d}.jsonl',encoding='utf8')]
