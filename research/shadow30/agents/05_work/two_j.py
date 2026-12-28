import pandas as pd,numpy as np
t=pd.read_csv('two.csv'); t['setting']=t.setting.fillna('').astype(str); b=t[t.idea=='base']; ds=sorted(b.day.unique()); h=ds[len(ds)//2]; rng=np.random.default_rng(3)
D=lambda x:x.sort_values('m').groupby('day').cost.apply(lambda v:100*((1+v/100).prod()-1)).reindex(ds).fillna(0)
o=D(b); key=lambda x:x.day+'|'+x.m.astype(str)
for (i,s),n in t[t.idea!='base'].groupby(['idea','setting']):
    if i.startswith('8'): n=pd.concat([t[(t.idea=='1 slow')&(t.setting=='20')],n[n.side=='opp']])
    z=(D(n)-o); v=z.values; q=[v[rng.integers(0,len(v),len(v))].mean() for _ in range(2000)]; tx=''
    if i[0] in '126':
        m=~key(b).isin(key(n)); k=m.sum(); c=b.cost.values; u=np.array([c[rng.permutation(len(c))[:k]].mean() for _ in range(2000)]); tx=f"refused {k} avg {b.cost[m].mean():+.2f} winners lost {(b.cost[m]>0).sum()} | random as good {(u<=b.cost[m].mean()).mean():.3f}"
    print(f"{i:12} {s:13} day {v.mean():+.2f} [{np.percentile(q,5):+.2f},{np.percentile(q,95):+.2f}] odd {v[::2].mean():+.2f} even {v[1::2].mean():+.2f} h1 {z[z.index<h].mean():+.2f} h2 {z[z.index>=h].mean():+.2f} avg {n.cost.mean():+.2f} n {len(n)} {tx}")
print('base day',o.mean().round(2),'losing',(o<0).sum(),'of',len(o)); x=pd.cut(b.mins,[0,5,10,15,20,25,30,45]); print(b.groupby(x,observed=True).cost.agg(['size','mean']).round(2).T.to_string())
