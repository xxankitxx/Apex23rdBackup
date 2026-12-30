import sys; sys.path[:0]=['research/sweet50','research/sweet50/agent_today']
import bench, numpy as np
from core import *
P=bench.load(); F=[]
for i,d in enumerate(P['days']):
    D=P['data'][d]; fin=D['fin']
    for r in D['rows']:
        if r[1] not in PAIR: continue
        t=r[0]; al=[x for x in fin if x.o<=t]; T=table(al); b=T.get(r[1]); g=lambda z:100*np.mean([q>0 for q in z]) if len(z)>4 else np.nan
        S=[x.r for x in al if x.rr==r[2]]; O=[x.r for x in al if x.rr!=r[2]]; R=[x for x in al if x.o>t-1800]
        L=sorted(T.values(),key=lambda q:-q.sum)[:10]; led=[y for q in L for y in q.tr if y.r>0]
        other=T.get(PAIR[1-PAIR.index(r[1])])
        f=dict(hour=t/3600,n=b.n if b else 0,last=b.last if b else np.nan,sum=b.sum if b else np.nan,other=other.sum if other else np.nan,pairsum=(b.sum if b else 0)+(other.sum if other else 0),
          sd=g(S),op=g(O),sdop=g(S)-g(O),rec=g([x.r for x in R]),recsd=g([x.r for x in R if x.rr==r[2]]),recop=g([x.r for x in R if x.rr!=r[2]]),recavg=np.mean([x.r for x in R]) if R else np.nan,
          ledside=np.mean([y.rr==r[2] for y in led]) if led else np.nan,all=g([x.r for x in al]),best=L[0].sum if L else np.nan,nposit=np.mean([q.sum>0 for q in T.values()]) if T else np.nan, nrec=len(R),
          big=sum(x.r>20 for x in R), lastfew=g([x.r for x in al[-10:]]), last10sd=g([x.r for x in [y for y in al if y.rr==r[2]][-10:]]),rank=sorted(T.values(),key=lambda q:-q.sum).index(b)/len(T) if b else np.nan)
        F.append((i,r[1],float(r[3][0]),f))
R=np.array([f[2] for f in F]); H=np.array([f[0]>=15 for f in F]); print(len(F),(R>0).mean(),R.mean())
for k in F[0][3]:
    v=np.array([f[3][k] for f in F],float); ok=~np.isnan(v); q=np.unique(np.nanquantile(v,[0,.33,.67,1])); 
    print(f'{k:9}',' | '.join(f'[{a:6.1f},{b:6.1f}] n{m.sum():3} w{100*(R[m]>0).mean():3.0f} a{R[m].mean():+5.1f} ({R[m&~H].mean():+5.1f},{R[m&H].mean():+5.1f})' for a,b in zip(q,q[1:]) for m in [ok&(v>=a)&((v<b)|(b==q[-1]))]), 'nan',(~ok).sum(), R[~ok].mean() if (~ok).any() else '')
