import json,sys
sys.path.insert(0,'D:/ApexOptions')
from apex.engine.agree import is_voice,_view_hist
from bisect import bisect_right
for d in('23','24'):
    p=json.load(open(f'D:/ApexOptions/data/paper/2026-12-{d}.json',encoding='utf8'))
    vo={b:(x.get('trades') or []) for b,x in p.items() if isinstance(x,dict) and is_voice(b)}
    L=[]
    if d=='24': L=[json.loads(l) for l in open('D:/ApexOptions/data/paper/readings_2026-12-24.jsonl',encoding='utf8')]
    ts=[x['ts'] for x in L]
    out=open(f'in{d}.jsonl','w');n=0
    for l in open(f'D:/ApexOptions/data/evidence/2026-12-{d}.jsonl',encoding='utf8'):
        r=json.loads(l)
        if not r['trade']: continue
        t=r['at'];side=r['contract'][1];src=r['trade'][3]
        a=dd=0
        for b,tr in vo.items():
            if b in(src,'conductor'):continue
            v=_view_hist(tr,t)
            if v: 
                if v==side:a+=1
                else:dd+=1
        f=(r.get('votes') or [{}]*3)[2]
        i=bisect_right(ts,t+1.5)-1        # line nearest, held forward
        m=L[i] if i>=0 and t-ts[i]<=75 else None
        if m and (not m['held'] or m['held']['key']!=r['trade'][0]): 
            if i+1<len(L) and L[i+1]['held'] and L[i+1]['held']['key']==r['trade'][0] and L[i+1]['ts']-t<=62: m=L[i+1]
        out.write(json.dumps(dict(at=t,received=r['received'],trade=r['trade'],contract=r['contract'],reading=r['reading'],detail=[q[:4]+[q[4]] for q in r['detail']],halted=r['halted'],own=f.get('own_response'),top=f.get('top_bid'),exit=f.get('exit_verdict'),peers=r.get('peers'),a=a,d=dd,m=m,marks=[(k,v.get('at'),v.get('call')) for _,s in (r.get('stages') or []) for k,v in s.items() if isinstance(v,dict)]))+'\n');n+=1
    print(d,n)
