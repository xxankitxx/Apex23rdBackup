import json,collections
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30))
hm=lambda t: datetime.fromtimestamp(t,IST).strftime('%H:%M:%S')
for d in ('23','24'):
    R=[json.loads(l) for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf-8')]
    print('DAY',d)
    runs=[]
    for r in R:
        k=(bool(r.get('halted')),str(r.get('guard')).split(' for ')[0].split(' quote ')[0])
        if runs and runs[-1][0]==k and r['at']-runs[-1][2]<60: runs[-1][2]=r['at'];runs[-1][3]+=1
        else: runs.append([k,r['at'],r['at'],1,{x:r.get(x) for x in ('gaps','stream','recovery','ageRejected','recorder')}])
    H=[x for x in runs if x[0][0]]
    print(len(H),'halted runs')
    for x in H[:12]: print('  ',x[0],hm(x[1]),hm(x[2]),x[3],x[4])
    by=collections.defaultdict(collections.Counter)
    for r in R:
        h=hm(r['at'])[:2]+(':00' if hm(r['at'])[3:5]<'30' else ':30')
        st='halt/'+str(r.get('guard'))[:14] if r.get('halted') else 'ok'
        by[h][st]+=1
        for i,x in enumerate(r.get('detail') or []):
            if not x[1] and not r.get('halted'): by[h]['r%d'%i]+=1
    for h in sorted(by): print(h,dict(by[h]))
    h=[r for r in R if r.get('halted') and r.get('guard') is None][:1]
    if h: print(json.dumps(h[0])[:1800])
