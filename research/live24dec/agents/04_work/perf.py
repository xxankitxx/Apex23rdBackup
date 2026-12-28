import json
for l in open('D:/ApexOptions/data/logs/perf_2026-12-24.jsonl',encoding='utf-8'):
    try:d=json.loads(l)
    except Exception:continue
    p=d.get('publication') or {}
    m=(p.get('max_ms') or 0)
    if '09:15'<=d['mkt']<='15:30' and (d['max']>1000 or m>500 or p.get('n',99)<90 or d['n']<450):
        w=p.get('worst') or {}
        print(d['wall'][11:],'ticks',d['n'],'p95',d['p95'],'max',d['max'],'pub n',p.get('n'),'max',m)
