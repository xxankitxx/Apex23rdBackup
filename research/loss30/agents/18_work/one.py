"""Is the one-second wait only good when the ask is out of line? All last30 trades, by the contract's own ask against put-call parity."""
from a import *
X,F=load(); X=X[X.day.isin(L.L30)&X.fairgap.notna()]; E=L.facts().drop_duplicates('trade').set_index('trade').expiry; O=[]
for d,g in X.groupby('day'):
    z=np.load(L.B.H+f'px/{d}.npz'); ix={str(k):i for i,k in enumerate(z['keys'])}; A=z['a'][:,:,3]
    j=np.array([ix[f'NIFTY|OPT|{E[t]}|{int(s)}|{r}'] for t,s,r in zip(g.trade,g.strike,g.rr)]); i=g.i.values.astype(int); q=pd.DataFrame(dict(kind=g.kind.values,exp=g.exp.values,day=d,gap=g.fairgap.values)); q['ok']=g.z.values>i+2
    for s in (1,2): q[f's{s}']=(A[j,i]/A[j,i+s]-1)*100
    O.append(q)
O=pd.concat(O); O=O[O.ok]; O['bin']=pd.cut(O.gap,[-99,-.5,0,.25,.5,1,99]); print(O.groupby(['kind','exp','bin'],observed=True)[['s1','s2']].agg(['size','mean']).round(3)); print(O.groupby(['kind','exp'])[['s1','s2']].mean().round(3))
k=O[(O.kind=='book')&(O.gap>=.5)]; m=k.groupby(['exp','day']).s1.mean(); print('days the wait saved money',(m>0).groupby('exp').agg(['sum','size']))
