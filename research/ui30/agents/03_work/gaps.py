import json,sys,collections,re
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30))
for day in ('2026-12-23','2026-12-24'):
    R=[json.loads(l) for l in open(f'D:/ApexOptions/data/evidence/{day}.jsonl',encoding='utf8')]
    ats=[r['at'] for r in R]
    print('=====',day,len(R),datetime.fromtimestamp(ats[0],IST),datetime.fromtimestamp(ats[-1],IST))
    d=[b-a for a,b in zip(ats,ats[1:])]
    print('record spacing: median',sorted(d)[len(d)//2],'>2s',sum(x>2 for x in d),'>4.5s',sum(x>4.5 for x in d),'>15s',sum(x>15 for x in d))
    held=[r for r in R if r.get('trade')]
    print('held recs',len(held),'score shown',sum(r['reading'][2] is not None for r in held),'halted',sum(bool(r['halted']) for r in held), 'trades',len({tuple(r['trade'][:3]) for r in held}))
    print('guards held',collections.Counter(re.sub(r'\d+','N',str(r.get('guard'))) for r in held).most_common(12))
    print('guards all',collections.Counter(re.sub(r'[\d.]+','N',str(r.get('guard'))) for r in R).most_common(12))
    print('halt keys', collections.Counter((bool(r['halted']),bool(r.get('guard'))) for r in R))
    ks=set().union(*[set(r) for r in held]); print(sorted(ks))
