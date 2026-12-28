import json,sys,collections
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30))
def hm(t): return datetime.fromtimestamp(t,IST).strftime('%H:%M:%S')
for d in ('23','24'):
    R=[]
    for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf-8'):
        try:R.append(json.loads(l))
        except Exception as e: print('bad',e)
    R=[r for r in R if isinstance(r.get('at'),(int,float))]
    print('DAY',d,len(R),hm(R[0]['at']),hm(R[-1]['at']))
    lag=sorted(r['received']-r['at'] for r in R if r.get('received'))
    n=len(lag);print(' observer lag p50 %.2f p95 %.2f p99 %.2f max %.1f  >2.2:%d >4.5:%d'%(lag[n//2],lag[int(n*.95)],lag[int(n*.99)],lag[-1],sum(x>2.2 for x in lag),sum(x>4.5 for x in lag)))
    g=[(b['at']-a['at'],a['at']) for a,b in zip(R,R[1:])]
    print(' gaps in at >2.2:',len([x for x in g if x[0]>2.2]),'>4.5:',[(round(x,1),hm(t)) for x,t in g if x>4.5][:30])
    c=collections.Counter();c2=collections.Counter()
    for r in R:
        c[(bool(r.get('halted')),str(r.get('guard'))[:110])]+=1
        c2[tuple(sorted(r.keys()))]+=1
    for k,v in c.most_common(14):print('  ',v,k)
    print(len(c2)); 
    rec=collections.Counter((r.get('recovery') or {}).get('why') for r in R);print(rec, R[-1].get('recovery'),R[-1].get('gaps'))
    miss=[collections.Counter() for _ in range(6)]
    fac=[0]*6;live=0
    for r in R:
        if r.get('halted') or not r.get('detail'):continue
        live+=1
        for i,x in enumerate(r['detail']):
            if not x[1]: fac[i]+=1;miss[i][str(x[4])[:70]]+=1
    print(' live',live,'rows missing',fac)
    for i in range(6):print('   row',i,miss[i].most_common(5))
