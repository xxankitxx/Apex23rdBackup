# The forecaster's own 15-second batches (role "sample"): when it was silent, and how often the minute row's exe label is not the one of the newest batch.
import json,bisect
from datetime import datetime
D='2026-12-24';R='D:/ApexOptions/';ep=lambda h:datetime.fromisoformat(f'{D}T{h}+05:30').timestamp();clock=lambda t:datetime.fromtimestamp(t).strftime('%H:%M:%S')
B={}
for l in open(R+f'data/paper/forecasts_{D}.jsonl',encoding='utf-8'):
    r=json.loads(l)
    if r['role']!='sample': continue
    s='|'.join(r['instrument'].split('|')[-2:]);B.setdefault(int(r['issued_t']),{})[s]=((r.get('extra') or {}).get('tag'),r['issued_t'])
T=sorted(B);print(len(T),'batches',clock(T[0]),clock(T[-1]),'contracts in a batch',{n:sum(len(v)==n for v in B.values()) for n in range(1,14) if any(len(v)==n for v in B.values())},'not on a 15 s mark',sum(t%15!=0 for t in T))
print('silent stretches over 16 s in the whole day:',[(clock(a),clock(b),b-a) for a,b in zip(T,T[1:]) if b-a>16])
spread=max(max(x[1] for x in v.values())-min(x[1] for x in v.values()) for v in B.values());print('one batch is written within %.3f s'%spread)
rows=[json.loads(l) for l in open(R+f'data/paper/readings_{D}.jsonl',encoding='utf-8')]
same=diff=none=ghost=0;ex=[]
for r in rows:
    i=bisect.bisect_right(T,r['ts'])-1
    if i<0: continue
    b=B[T[i]] if r['ts']-T[i]<=15.5 else None;f=r['forecast']
    if b is None or f is None:
        none+=(b is None)==(f is None);ghost+=(b is None)!=(f is None)
        if (b is None)!=(f is None): ex.append((clock(r['ts']),'batch',b and list(b)[:3],'row',f and {k:v['strike'] for k,v in f.items()}))
        continue
    for s in ('CE','PE'):
        e=next((float(k.split('|')[0]) for k,v in b.items() if k.endswith(s) and v[0]=='exe'),None);w=(f.get(s) or {}).get('strike')
        if e==w: same+=1
        else: diff+=1
print('at the minute rows: same exe strike',same,'other',diff,'; both without a forecast',none,'; only one of them',ghost,ex[:8])
for n,a,b in (('apex','09:25:00','09:48:00'),('orb','09:47:00','10:29:00'),('loss','11:03:00','11:13:00'),('ce','11:52:00','12:18:00')):
    t=ep(a);tot=wrong=0;gh=0
    while t<ep(b):
        i=bisect.bisect_right(T,t)-1;m=next((r for r in reversed(rows) if r['ts']<=t),None);bb=B[T[i]] if t-T[i]<=15.5 else None;f=m and m['forecast']
        for s in ('CE','PE'):
            w=((f or {}).get(s) or {}).get('strike');e=bb and next((float(k.split('|')[0]) for k,v in bb.items() if k.endswith(s) and v[0]=='exe'),None)
            if w is not None and e is not None: tot+=1;wrong+=w!=e
            if w is not None and bb is None: gh+=.5
        t+=1
    print(n,'seconds x sides',tot,'exe label of the minute row not the one of the newest batch',wrong,'(%.1f %%)'%(100*wrong/tot),'; seconds with a forecast on the rig and none in the engine',int(gh))
