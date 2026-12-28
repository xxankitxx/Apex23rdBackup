import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import json,bench30 as Q,pandas as pd
d=json.load(open('D:/ApexOptions/data/paper/2026-12-24.json'))
print(type(d), list(d)[:20])
b=d.get('books') or d
x=b['conductor']; print(x.keys() if isinstance(x,dict) else type(x))
t=x['trades'][0]; print({k:(v if len(str(v))<80 else str(v)[:80]) for k,v in t.items()})
print(len(Q.L30),Q.L30,Q.E16)
T=pd.concat([Q.early(),Q.t30()]); 
g=T.groupby('book').agg(first=('day','min'),last=('day','max'),days=('day','nunique'),n=('day','size'))
for k in ['apex_edge','spot_orb45','ts_c20_9y','noise_brk','c20_9y','spot_pb45','mem_brk','itm_vw','random_entry']: print(k,g.loc[k].tolist())
print(g[g.index.str.startswith('cond')|g.index.str.startswith('trial')])
