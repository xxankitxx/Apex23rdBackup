import json,collections
from datetime import datetime,timezone,timedelta
IST=timezone(timedelta(hours=5,minutes=30)); hm=lambda t:datetime.fromtimestamp(t,IST).strftime('%H:%M:%S')
for d in ('2026-12-23','2026-12-24'):
    R=[json.loads(l) for l in open(f'data/evidence/{d}.jsonl',encoding='utf8')]
    # after each guard gap: seconds until each row is back
    ends=[]
    p=False
    for i,r in enumerate(R):
        if p and not r['halted'] : ends.append(i)
        p=bool(r['halted']) and bool(r.get('guard'))
    for i in ends:
        t0=R[i]['at']; back={}
        for r in R[i:i+400]:
            if r['halted']: break
            for j,n in enumerate(('avwap','stocks','queue','oi','levels','sellers')):
                if r['detail'][j][1] and n not in back: back[n]=round(r['at']-t0)
            if r['reading'][2] is not None and 'SCORE' not in back: back['SCORE']=round(r['at']-t0)
        print(d,hm(t0),'held' if R[i]['trade'] else 'flat',back)
    # sellers/oi missing spells >30s
    for j,n in ((1,'stocks'),(3,'oi'),(5,'sellers')):
        s=None;out=[]
        for r in R:
            m=not r['halted'] and not r['detail'][j][1]
            if m and s is None:s=r['at']
            if not m and s is not None:
                if r['at']-s>20: out.append((hm(s),round(r['at']-s)))
                s=None
        print('  ',n,'spells >20 s',len(out),out[:14])
