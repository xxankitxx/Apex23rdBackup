import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
from rep import *
T=pd.concat([Q.t30().assign(p='30'),Q.early().assign(p='e')]); k=lambda q:set(q.day+q.rr+q.strike.astype(str)+(q.t_in).round(-1).astype(str)+(q.t_out).round(-1).astype(str))
for p in('30','e'):
    f=lambda b,z:T[(T.book==b)&(T.p==p)&((T.dte==0)==z)]; print(p,'spot_dual expiry',len(k(f('spot_dual',True))),'same in spot_dc12_t12',len(k(f('spot_dual',True))&k(f('spot_dc12_t12',True))),'| other days',len(k(f('spot_dual',False))),'same in spot_pb45',len(k(f('spot_dual',False))&k(f('spot_pb45',False))),'of',len(f('spot_pb45',False)))
a=T[(T.book=='spot_dual')]; b=T[T.book=='spot_dual_rg']; kk=lambda q:q.day+q.rr+q.strike.astype(str)+(q.t_in).round(-1).astype(str); g=a[~kk(a).isin(set(kk(b)))]; print(g[['p','day','rr','strike','cost','reason']].to_string())
rng=np.random.default_rng(0)
for b,bk in(('RG','spot_dual_rg'),('LT','lvl_trail')):
    x=X[X.day.isin(Q.L30)&X.books.str.split().apply(lambda v:bk in v)]
    for o,n in(('none','A1'),('none','A2'),('A1','A2'),('none','A3'),('A1','G')):
        z=(day(x,f'{b}:{n}')-day(x,f'{b}:{o}')).values; m=z[rng.integers(0,len(z),(4000,len(z)))].mean(1); print(b,o,n,cmp(x,f'{b}:{o}',f'{b}:{n}')[:200],'range %.2f to %.2f'%tuple(np.percentile(m,[5,95])))
