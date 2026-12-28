import json,collections
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30)); T=lambda x:datetime.fromtimestamp(x,IST).strftime('%H:%M:%S')
for day in ('2026-12-23','2026-12-24'):
    R=[json.loads(l) for l in open(f'D:/ApexOptions/data/evidence/{day}.jsonl',encoding='utf8')]
    print('==',day)
    s=None;o=[]
    for r in R:
        k=(r['halted'],r.get('guard'),bool(r.get('trade')))
        kk=(r['halted'],(r.get('guard') or '')[:12],bool(r.get('trade')))
        if s is None or s[0]!=kk:
            if s:o.append((s[0],T(s[1]),round(r['at']-s[1],1)))
            s=(kk,r['at'])
    o.append((s[0],T(s[1]),round(R[-1]['at']-s[1],1)))
    h=[x for x in o if x[0][0]]
    print('halt runs',len(h)); 
    for x in h[:25]:print(x)
    if len(h)>25: print('...',sorted(x[2] for x in h)[-10:], collections.Counter(x[1][:2] for x in h))
    print('spacing>2.5 ',[(T(a['at']),round(b['at']-a['at'],1),bool(a.get('trade'))) for a,b in zip(R,R[1:]) if b['at']-a['at']>2.5])
    p=None
    for r in R:
        q=(r['recovery']['hard'],r['recovery']['soft'],r['recovery']['why'],r['stream'][0],r['stream'][1],r['worker'][-6:])
        if q!=p and r.get('trade'): print(T(r['at']),'held recovery',q)
        p=q
    lat=sorted(r['received']-r['at'] for r in R if r.get('trade')); print('held receive delay p50/p99/max',lat[len(lat)//2],lat[int(.99*len(lat))],lat[-1])
    print('supplemental',[r.get('supplemental') for r in R if r.get('supplemental')][:1], 'exitPending',sum(bool(r.get('exitPending')) for r in R))
