# if "pending" were ignored, how many scored rows would still be Mixed?  p,n from the logged signed points (overlap not logged => p,n are lower bounds, so this OVERSTATES the escapes)
import json,collections as C
for d in ('23','24'):
    c=C.Counter()
    for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf-8'):
        r=json.loads(l); net,cov,score=r['reading'][:3]
        if score is None: continue
        h='held' if r.get('trade') else 'flat'; c[h,'scored']+=1
        pts=[x[3] or 0 for x in r['detail']]; p=sum(x for x in pts if x>0); n=-sum(x for x in pts if x<0); miss=100-cov
        c[h,'need |net|>=35+missing']+=abs(net)-miss>=35
        c[h,'and robust']+=abs(net)-miss>=35 and min(p,n)+miss<max(p,n)/3
        c[h,'and not pending']+=abs(net)-miss>=35 and min(p,n)+miss<max(p,n)/3 and not r['reading'][5]
        c[h,'maxnet']=max(c[h,'maxnet'],round(abs(net),1))
    print(d,dict(c))
