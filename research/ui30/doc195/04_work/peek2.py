"""Look at the raw seconds around the first full-size +5 % bid for some trades, and the full survival curve over 10 seconds."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import json,math,time,numpy as np
R='D:/ApexOptions/'; H=R+'research/ui30/doc195/04_work/'; t0=time.time()
P=[r for r in json.load(open(H+'paths.json')) if r['ok'] and r['out']<0 and r.get('hi_sized',-99)>=5]; J=json.load(open(H+'acct.json'))
S=np.zeros((12,3),int); shown=0; tot=[]
for day in sorted({r['day'] for r in P}):
    z=np.load(R+f'research/books25dec/px/{day}.npz',allow_pickle=False); ix={str(x):i for i,x in enumerate(z['keys'])}; base=int(z['base']); A=z['a']; AG=z['age']
    for r in (r for r in P if r['day']==day):
        t=J[day]['trades'][r['n']-1]; ti=float(t['t_in']); q=r['qty']; a=np.round(A[ix[r['key']]].astype(float),2); ag=AG[ix[r['key']]]
        i=math.floor(ti)-base; j=math.floor(ti+r['hold'])-base; s=np.arange(i+1,j); bid,bq,ask=a[s,1],a[s,2],a[s,3]
        with np.errstate(invalid='ignore'): ok=(ag[s]==0)&(bid>0)&(ask>=bid)&(ask<=1.05*bid)&(bq>0)&(a[s,4]>0); good=ok&(bq>=q)&(bid>=1.05*r['paid']-1e-9)
        f=np.where(good)[0][0]
        for d in range(12):
            if f+d>=len(s) or not ok[f+d]: S[d,2]+=1
            else: S[d,0 if good[f+d] else 1]+=1
        if shown<6 and day>'2026-11-02':
            shown+=1; print(day,r['time_in'],'need',q,'paid',r['paid'],'level',round(1.05*r['paid'],2)); print('   ',' '.join(f"{bid[x]:.2f}x{int(bq[x])}{'*' if good[x] else ''}" for x in range(max(0,f-2),min(len(s),f+9))))
    del A,AG,z
    if time.time()-t0>48: print('stopped at',day); break
print('seconds after the first full-size sight: yes / no / no fresh packet'); print('\n'.join(f'{d:3d}  {S[d,0]:3d} {S[d,1]:3d} {S[d,2]:3d}' for d in range(12)))
