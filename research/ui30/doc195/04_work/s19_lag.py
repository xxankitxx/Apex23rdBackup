"""Step 19: is the 'volatility' part of step 18 only the printed index being late at the purchase? Then it must arise in the first seconds.
Fixed before looking: the first 10 seconds against the rest of the trade; calls and puts apart. Hindsight, one setting."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,math,time,datetime as dt,random,re,numpy as np
R='D:/ApexOptions/'; H=R+'research/ui30/doc195/04_work/'; t0=time.time(); F=H+'lag.json'
src=open(H+'s18_why.py',encoding='utf-8').read(); ns={'math':math,'RATE':.065}; exec(src[src.index('N=lambda'):src.index('for day in sorted')],ns); bs,iv=ns['bs'],ns['iv']
P=[r for r in json.load(open(H+'paths.json')) if r['ok']]; J=json.load(open(H+'acct.json')); W={(d,x['n']):x for d,v in json.load(open(H+'why.json')).items() for x in v}
out=json.load(open(F)) if os.path.exists(F) else {}
for day in sorted({r['day'] for r in P}):
    if day in out: continue
    if time.time()-t0>45: print('stopped before',day,'run again'); break
    z=np.load(R+f'research/books25dec/px/{day}.npz',allow_pickle=False); ix={str(x):i for i,x in enumerate(z['keys'])}; base=int(z['base']); A=z['a']; L=[]; spot=A[ix['NIFTY|SPOT'],:,0].astype(float)
    for r in (r for r in P if r['day']==day and W[(day,r['n'])]['split']):
        w=W[(day,r['n'])]; ti=float(J[day]['trades'][r['n']-1]['t_in']); te=ti+min(10,r['hold']); a=A[ix[r['key']]].astype(float); j=math.floor(te-.5)-base
        _,_,exp,K,rr=r['key'].split('|'); K=float(K); cp=1 if rr=='CE' else -1; end=dt.datetime.fromisoformat(exp+'T15:30:00+05:30').timestamp(); T1=(end-te)/(365*86400)
        m1,S1=(a[j,1]+a[j,3])/2,spot[j]; L.append(dict(day=day,rr=rr,win=r['out']>0,vol=w['vol'],nifty=w['nifty'],first=round((m1-bs(S1,K,T1,w['iv']/100,cp))*r['qty'],2) if m1>0 and S1>0 else None))
    out[day]=L; del A,z
json.dump(out,open(F,'w')); X=[x for v in out.values() for x in v if x['first'] is not None]; print(len(X),'trades',round(time.time()-t0,1),'s')
for nm,f in (('losers',lambda x:not x['win']),('winners',lambda x:x['win'])):
    for side in ('CE','PE',None):
        Y=[x for x in X if f(x) and (side is None or x['rr']==side)]; D={}
        for x in Y: D.setdefault(x['day'],[]).append(x['vol'])
        random.seed(195); ds=list(D.values()); sim=sorted(sum(sum(random.choice(ds)) for _ in ds) for _ in range(4000))
        print(f"{nm:8s}{side or 'both':5s}{len(Y):4d} | volatility part {sum(x['vol'] for x in Y):+10,.0f} (whole days resampled {sim[100]:+,.0f} to {sim[3899]:+,.0f}) of which first 10 s {sum(x['first'] for x in Y):+10,.0f}, afterwards {sum(x['vol']-x['first'] for x in Y):+10,.0f} | Nifty {sum(x['nifty'] for x in Y):+11,.0f}")
