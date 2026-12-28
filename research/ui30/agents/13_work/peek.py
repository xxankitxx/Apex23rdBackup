import json,collections
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30));T=lambda x:datetime.fromtimestamp(x,IST).strftime('%H:%M:%S')
d=json.load(open('D:/ApexOptions/data/paper/2026-12-24.json',encoding='utf8'))
c=d['conductor'] if 'conductor' in d else d['books']['conductor']
print({k:(v if len(str(v))<300 else '..') for k,v in c.items()})
for t in c['trades'][:2]:
    print({k:v for k,v in t.items() if k not in('advisors','conviction','weather_trig','edge_trig','weather_hold','signal')}.__repr__()[:3500])
    cv=t.get('conviction') or {}; print('CONV',json.dumps(cv)[:3500])
for day in('2026-12-23','2026-12-24'):
    R=[json.loads(l) for l in open(f'D:/ApexOptions/data/evidence/{day}.jsonl',encoding='utf8')]
    H=[r for r in R if r.get('trade')]
    print(day,len(R),len(H),T(R[0]['at']),T(R[-1]['at']))
    print({k:str(v)[:160] for k,v in H[500].items()})
    print('levels',H[500]['levels']); print('guards',collections.Counter((bool(r['halted']),str(r.get('guard'))[:60]) for r in R).most_common(12))
