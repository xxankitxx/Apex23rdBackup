"""Step 11: how long the good price stayed. The screened losses whose WHOLE quantity stood at the best bid at +5 % or more over the price
paid: is it still there one and two seconds after the first such second (the account needs about that long to sell)?
Design fixed before looking: first such second only, 1 and 2 seconds later, one threshold (+5 %). Runs in parts under a minute."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,math,time,numpy as np
R='D:/ApexOptions/'; H=R+'research/ui30/doc195/04_work/'; t0=time.time()
P=[r for r in json.load(open(H+'paths.json')) if r['ok'] and r['out']<0 and r.get('hi_sized',-99)>=5]
J=json.load(open(H+'acct.json')); F=H+'vanish.json'; out=json.load(open(F)) if os.path.exists(F) else {}
for day in sorted({r['day'] for r in P}):
    if day in out: continue
    if time.time()-t0>45: print('stopped before',day,'run again'); break
    z=np.load(R+f'research/books25dec/px/{day}.npz',allow_pickle=False); ix={str(x):i for i,x in enumerate(z['keys'])}; base=int(z['base']); A=z['a']; AG=z['age']; L=[]
    for r in (r for r in P if r['day']==day):
        t=J[day]['trades'][r['n']-1]; ti=float(t['t_in']); to=ti+r['hold']; q=r['qty']
        a=np.round(A[ix[r['key']]].astype(float),2); ag=AG[ix[r['key']]]; i=math.floor(ti)-base; j=math.floor(to)-base; s=np.arange(i+1,j)
        bid,bq,ask=a[s,1],a[s,2],a[s,3]
        with np.errstate(invalid='ignore'): ok=(ag[s]==0)&(bid>0)&(ask>=bid)&(ask<=1.05*bid)&(bq>0)&(a[s,4]>0); good=ok&(bq>=q)&(bid>=1.05*r['paid']-1e-9)
        k=np.where(good)[0]
        if not len(k): L.append(dict(n=r['n'],none=True)); continue
        f=k[0]; w=lambda d: None if f+d>=len(s) or not ok[f+d] else bool(good[f+d]); pr=lambda d: None if f+d>=len(s) or not ok[f+d] else bool(bid[f+d]>=1.05*r['paid']-1e-9)
        L.append(dict(n=r['n'],t=r['time_in'],first=int(s[f]+base-math.floor(ti)),secs=int(good.sum()),held=len(s),one=w(1),two=w(2),px1=pr(1),px2=pr(2)))
    out[day]=L; del A,AG,z
json.dump(out,open(F,'w'))
X=[x for v in out.values() for x in v]; print('days',len(out),'trades',len(X),'of',len(P),round(time.time()-t0,1),'s')
if len(X)==len(P):
    X=[x for x in X if not x.get('none')]
    for k,name in (('one','whole quantity still bid at +5 % 1 s later'),('two','... 2 s later'),('px1','price alone still +5 % 1 s later'),('px2','... 2 s later')): print(name,sum(x[k] is True for x in X),'yes',sum(x[k] is False for x in X),'no',sum(x[k] is None for x in X),'no fresh packet')
    d=np.array([x['secs'] for x in X]); print('seconds with the whole quantity at +5 % in a trade: median',np.median(d),'quarter',np.percentile(d,[25,75]),'only 1 or 2 seconds:',int((d<=2).sum()),'5 or fewer',int((d<=5).sum()),'of',len(d))
