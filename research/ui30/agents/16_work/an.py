import json,collections,sys,datetime as dt
import numpy as np
for day in('2026-12-24','2026-12-23'):
    r=[json.loads(x) for x in open(f'trace_{day}.jsonl') if x.endswith('\n')]; n=len(r); print('\n',day,n,r[-1]['t'])
    s=lambda x:sum(int(a)*b for a,b in zip(x.split(':'),(3600,60,1)))
    T=np.array([s(x['t']) for x in r]); F=np.array([x['F'] or np.nan for x in r],float)
    live=[x for x in r if x['ok'] and not x['warm'] and not x['stale']]; print('live share',round(len(live)/n,3))
    print('read',collections.Counter((('H' if x['held'] else 'F'),x['v']) for x in live).most_common())
    w=[x['v'] for x in live]; print('read changes',sum(a!=b for a,b in zip(w,w[1:])))
    print('stand',collections.Counter(x['stand'] for x in live)); w=[x['stand'] for x in live]; print('stand changes',sum(a!=b for a,b in zip(w,w[1:])))
    print('r5',collections.Counter(x['r5'] for x in live),'conf untested',round(sum(x['conf']=='untested today' for x in live)/len(live),2),'dirh',collections.Counter(tuple(x['dirh']) for x in live).most_common(4),'buy',sum(bool(x['buy']) for x in live))
    for k,h in(('z1',60),('z2',120)):
        for lo,hi in((.15,.35),(.35,9)):
            m=[i for i,x in enumerate(r) if x[k] is not None and lo<=abs(x[k])<hi]; hit=[];mv=[]
            for i in m:
                j=np.searchsorted(T,T[i]+h)
                if j<n and T[j]-T[i]-h<10 and np.isfinite(F[i]+F[j]) and F[j]!=F[i]: d=np.sign(r[i][k])*(F[j]-F[i]); hit.append(d>0); mv.append(d)
            print(k,lo,'share of time',round(len(m)/n,3),'right',round(np.mean(hit),3) if hit else None,'pts',round(np.mean(mv),2) if mv else None,len(hit),'avg stretch s',round(5*len(m)/max(1,sum(1 for a,b in zip([-9]+m,m) if b-a>1))))
    hit=[]
    for i,x in enumerate(r):
        if x['stand'] in('BULLISH','BEARISH'):
            j=np.searchsorted(T,T[i]+900)
            if j<n: hit.append((1 if x['stand']=='BULLISH' else -1)*(F[j]-F[i]))
    print('stand 15m right',round(np.mean(np.array(hit)>0),3) if hit else None,'pts',round(np.nanmean(hit),1) if hit else None)
    ra=[x['rent'] for x in live if x['rent']]; print('paid share',round(np.mean(np.array(ra)>=1),2),'flips',sum((a>=1)!=(b>=1) for a,b in zip(ra,ra[1:])))
    conf=[(x['stand'],x['v']) for x in live if x['held']]; print('held combos',collections.Counter(conf).most_common(8))
