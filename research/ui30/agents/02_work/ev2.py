import json,collections
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30))
hm=lambda t:datetime.fromtimestamp(t,IST).strftime('%H:%M:%S')
for day in ('2026-12-23','2026-12-24'):
    b=collections.OrderedDict()
    for l in open(f'data/evidence/{day}.jsonl',encoding='utf8'):
        r=json.loads(l); k=hm(r['at'])[:4]+'0'
        c=b.setdefault(k,collections.Counter()); c['n']+=1
        if r['halted']: c['halt']+=1; c['noguard']+=not r.get('guard')
        else:
            for i,nm in enumerate(('av','st','qu','oi','lv','se')):
                if not r['detail'][i][1]: c[nm]+=1
        if r['reading'][2] is not None:c['score']+=1
        if r['trade']:c['held']+=1
        if 'received' in r:
            d=r['received']-r['at']; c['maxd']=max(c['maxd'],round(d,1)); 
    print(day)
    for k,c in b.items(): print(k,dict(c))
r=json.loads(l); print({k:(v if len(str(v))<300 else str(v)[:300]) for k,v in r.items()})
