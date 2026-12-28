import json,collections
from datetime import datetime,timezone,timedelta
# held records: skipping gaps; count hidden/blank by cause while a trade is on, and per trade duration + 'desks' ready
IST=timezone(timedelta(hours=5,minutes=30)); hm=lambda t:datetime.fromtimestamp(t,IST).strftime('%H:%M:%S')
for d in ('2026-12-23','2026-12-24'):
    ss=[];prev=None;c=collections.Counter()
    for l in open(f'data/evidence/{d}.jsonl',encoding='utf8'):
        r=json.loads(l)
        cov=r['reading'][1] or 0; ess=r['reading'][4]; ok=not r['halted']
        k='paused' if not ok else 'score' if r['reading'][2] is not None else 'cov<75' if cov<74.995 else 'bidsize/essential' if not ess else 'queue/other'
        c[(bool(r['trade']),k)]+=1
        if ok:
            c['alone six rows ok' if all(x[1] for x in r['detail']) else 'some row missing']+=1
            c['cov>=25' if cov>=25 else 'cov<25']+=1
    print(d,{str(k):v for k,v in c.items()})
