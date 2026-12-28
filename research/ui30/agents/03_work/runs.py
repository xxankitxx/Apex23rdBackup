import json,collections,re
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30)); T=lambda x:datetime.fromtimestamp(x,IST).strftime('%H:%M:%S')
NAMES=['AVWAP','Nifty50','Queue','OI','S&R','Seller']
for day in ('2026-12-23','2026-12-24'):
    R=[json.loads(l) for l in open(f'D:/ApexOptions/data/evidence/{day}.jsonl',encoding='utf8')]
    byT=collections.OrderedDict()
    for r in R:
        if r.get('trade'): byT.setdefault((r['trade'][0],r['trade'][1]),[]).append(r)
    print('=====',day)
    for k,rs in byT.items(): print(k[0],T(rs[0]['at']),T(rs[-1]['at']),len(rs),rs[0]['trade'][3],'qty',collections.Counter(r['contract'][2] for r in rs), 'unshown',sum(r['reading'][2] is None for r in rs))
    def runs(ok):
        out=[]
        for rs in byT.values():
            s=None
            for i,r in enumerate(rs):
                o=ok(r)
                if not o and s is None: s=r['at'];lead=(i==0)
                if o and s is not None: out.append((r['at']-s,lead,s));s=None
            if s is not None: out.append((rs[-1]['at']-s,'tail',s))
        return out
    def summ(n,o):
        d=sorted(x[0] for x in o)
        if not d: print(n,'none');return
        q=lambda p:d[min(len(d)-1,int(p*len(d)))]
        print(f'{n}: gaps {len(d)} median {q(.5):.1f} p90 {q(.9):.1f} p95 {q(.95):.1f} max {d[-1]:.1f} total {sum(d):.0f}s | >5s {sum(x>5 for x in d)} >15 {sum(x>15 for x in d)} >30 {sum(x>30 for x in d)} >60 {sum(x>60 for x in d)} lead {[round(x[0],1) for x in o if x[1] is True]}')
    summ('score',runs(lambda r:r['reading'][2] is not None))
    for i,n in enumerate(NAMES): summ(n,runs(lambda r:(r['detail'][i][1] or 0)>0))
    summ('peers',runs(lambda r:(r.get('peers')or{}).get('state')=='complete'))
    summ('halted',runs(lambda r:not r['halted']))
    # cause of score loss
    c=collections.Counter()
    for rs in byT.values():
        for r in rs:
            if r['reading'][2] is None: c[(r['reading'][3],'cov>=75' if r['reading'][1]>=75 else 'cov<75',str(r['reading'][4:]),tuple(NAMES[i] for i in range(6) if not (r['detail'][i][1] or 0)>0))]+=1
    for x in c.most_common(14): print(x)
    rc=collections.Counter((NAMES[i],r['detail'][i][4]) for rs in byT.values() for r in rs for i in range(6) if not (r['detail'][i][1] or 0)>0)
    for x in rc.most_common(20): print('  reason',x)
