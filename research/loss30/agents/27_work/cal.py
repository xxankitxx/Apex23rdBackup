"""recorded days: true seconds against 'next minute's opening price', for the two-year method"""
import sys;sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/loss30/agents/27_work']
import tools as L,numpy as np,pandas as pd
from eng import *
r=[]
for d in L.ALL[int(sys.argv[1])::2]:
    z=np.load(f'D:/ApexOptions/research/itm5dec/out/opt_{d}.npz',allow_pickle=True); Ks=z['K'].astype(float); exp=str(z['expiry'])==d; B=z['bid'];A=z['ask']; sp=pd.Series(L.B.day(d).spot[900:900+22501]).ffill().bfill().values.astype(float); P=(B,A,sp,Ks)
    for b in ('apex_edge','orb_right','c20_9y','spot_dc12_t12','spot_dual','random_entry'):
        T=[x for x in L.legs(b,d) if x.get('expiry',str(z['expiry']))==str(z['expiry']) and x['z']<23300 and x['a']>900]
        if not T: continue
        ti,to=(np.array([x[k]-900 for x in T]) for k in 'az'); s=np.array([1 if x['rr']=='CE' else -1 for x in T]);K=np.array([float(x['strike']) for x in T]); t2,o2=(ti//60+1)*60,(to//60+1)*60
        for i,x in (('0','own'),('A',200),('C',100),('D',200)):
            g=price(P,i,x,ti,to,s,K,exp)[0]*65; h=price(P,i,x,t2,o2,s,K,exp)[0]*65; r+=[(b,i,u,v) for u,v in zip(g,h)]
print(pd.DataFrame(r,columns='book idea true minute'.split()).groupby(['book','idea']).mean().round(0).unstack().to_string())
