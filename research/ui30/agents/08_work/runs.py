import json,collections
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30));hm=lambda t:datetime.fromtimestamp(t,IST).strftime('%H:%M:%S')
N=['AVWAP','Stocks','Queue','OI','Levels','WingIV']
for d in('23','24'):
    R=[json.loads(l) for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf-8')]
    for i in range(6):
        runs=[];cur=None
        for a,b in zip(R,R[1:]+[None]):
            bad=(not a.get('halted')) and a.get('detail') and not a['detail'][i][1]
            if bad:
                e=min(a['at']+1.5,b['at']) if b else a['at']+1
                if cur and a['at']-cur[1]<2.5: cur[1]=e
                else:
                    cur=[a['at'],e,str(a['detail'][i][4])[:28]];runs.append(cur)
        print(d,N[i],'spells',len(runs),'secs',round(sum(x[1]-x[0] for x in runs)), sorted([(round(x[1]-x[0]),hm(x[0]),x[2]) for x in runs],reverse=True)[:9])
    held=[r for r in R if r.get('trade')]
    print(d,'held records',len(held),'halted',sum(bool(r.get('halted')) for r in held),'rows missing',[sum(1 for r in held if not r.get('halted') and not r['detail'][i][1]) for i in range(6)])
