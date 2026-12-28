# One pass: flat rows of 24 Dec with the minute readings carried forward (agent 04's method), and every stage call of both days.
import json
from bisect import bisect_right
L=[json.loads(l) for l in open('D:/ApexOptions/data/paper/readings_2026-12-24.jsonl',encoding='utf8')]
ts=[x['ts'] for x in L]; out=open('flat24.jsonl','w'); st=open('stages.jsonl','w'); n=0
for d in('23','24'):
    for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf8'):
        if d=='23' and '"stages":' not in l: continue
        r=json.loads(l)
        for i,s in r.get('stages') or []:
            for k,v in s.items():
                if isinstance(v,dict): st.write(json.dumps(dict(d=d,row=r['at'],id=i,k=k,at=v.get('at'),lag=v.get('lag'),gap=v.get('gap'),by=v.get('capturedBy'),call=v.get('call')))+'\n')
        if d=='23' or r['trade']: continue
        t=r['at']; i=bisect_right(ts,t+1.5)-1; m=L[i] if i>=0 and t-ts[i]<=75 else None
        for w,q in (('main',r),('other',r.get('other'))):
            if not q: continue
            out.write(json.dumps(dict(at=t,w=w,c=q['contract'],r=q['reading'],h=r['halted'],m={k:m.get(k) for k in('now','forecast','watch','premium','lab')} if m else None))+'\n'); n+=1
print(n)
