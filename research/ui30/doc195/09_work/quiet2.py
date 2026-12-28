# The stricter count: quantity that first shows up in a packet arriving MORE than 5 s after the stamp it carries (a fresh stamp is 1 to 3 s old
# on arrival, so such a trade cannot belong to that second). If there is any, trading had not stopped: only the stamp stood still.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from collections import Counter
from rebuild import load,T
for dd in ('23','24'):
    day,op,E,P=load(dd); P=[r for r in P if r[6]>=op and r[1]<=op+6.25*3600]
    hold=None; base=0; ttq=0; n=0; inside=False; cnt=Counter(); vol=0; ex=[]; pxch=0; first=None; dur=[]
    for r in P:
        t,l,q,px=r[1],r[6],r[5],r[2]
        if hold is not None and l<hold[0]-2: ttq=max(ttq,q); continue
        if hold is None or l!=hold[0]:
            if inside: cnt['quantity rose' if rose else 'price moved only' if pxm else 'nothing traded']+=1; vol+=rose; dur.append(t-hold[0]); (ex.append((T(hold[0]),round(t-hold[0],1),rose)) if rose and len(ex)<8 else None)
            hold=(l,px); inside=False; rose=0; pxm=False
        if t-l>5:
            if not inside: inside=True; rose=0; pxm=False
            if q>ttq and ttq: rose+=q-ttq
            if px!=hold[1]: pxm=True
        ttq=max(ttq,q)
    tot=P[-1][5]-P[0][5]; n=sum(cnt.values())
    print(day,'stretches',n,dict(cnt),'| quantity traded inside them',vol,f'= {100*vol/tot:.2f}% of the day','| examples (stamp, seconds until the next stamp, quantity)',ex)
