# How restless is each thing the row could print? Changes per hour, second to second, on the rebuilt futures chart (repair on, base + OI peaks + AVWAP), 23 and 24 Dec.
# A call looks up, a put looks down; the figure is the mean of the two. Steady: a level counts as passed only when the price is one zone half-width beyond it.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sys,numpy as np
W=sys.argv[1]
for dd in ('23','24'):
    R=[json.loads(l) for l in open(f'{W}/c_{dd}_FUT_1_more.jsonl')]; T=np.array([r[0] for r in R]); c=np.diff(T)==1; H=c.sum()/3600
    ch=lambda a:sum(1 for i in range(len(a)-1) if c[i] and a[i]!=a[i+1])/H
    pts=[r[1] for r in R]; out={}
    out['points, two decimals']=[ch([f'{p:.2f}' for p in pts])]*2
    read=[100*r[1]/r[2] if r[2] else 0 for r in R]; out['balance (today’s big number), two decimals']=[ch([f'{x:.2f}' for x in read])]*2
    out['balance, sign only']=[ch([int(np.sign(round(x,2))) for x in read])]*2; out['points, whole']=[ch([round(p) for p in pts])]*2
    for nm,k in (('call',8),('put',9)):
        L=[r[k] for r in R]
        add=lambda n,a:out.setdefault(n,[]).append(ch(a))
        add('distance, whole points',[None if x is None else round(x[1]) for x in L]); add('distance, to the nearest 5',[None if x is None else 5*round(x[1]/5) for x in L])
        add('next level (its price)',[None if x is None else round(x[0]) for x in L]); add('next level and "held 2 of 3"',[None if x is None else (round(x[0]),x[2],x[3]) for x in L])
        add('"held 2 of 3" alone',[None if x is None else (x[2],x[3]) for x in L]); add('tested or not (solid or hollow)',[None if x is None else x[2]+x[3]>0 for x in L])
        # steady: keep the level until the price is one half-width past it, or a nearer level appears more than one half-width away from the price
        s=[]; cur=None; way=1 if nm=='call' else -1
        for r,x in zip(R,L):
            px,w=r[5],r[10]
            if cur is not None and (px-cur[0])*way>w: cur=None
            if x is not None and (cur is None or abs(x[0]-px)<abs(cur[0]-px)-w or x[4]==cur[4]): cur=x
            s.append(cur)
        add('steady next level (its price)',[None if x is None else round(x[0]) for x in s]); add('steady next level and "held 2 of 3"',[None if x is None else (round(x[0]),x[2],x[3]) for x in s])
    print(dd,'Dec, hours read',round(H,2)); [print(f'   {np.mean(v):6.0f} changes an hour   {k}') for k,v in out.items()]
