import pandas as pd,numpy as np
W='D:/ApexOptions/research/loss30/agents/05_work/'; t=pd.concat([pd.read_csv(W+f'two{h}.csv') for h in range(4)]).drop_duplicates(['idea','setting','day','m']); t['setting']=t.setting.astype(str).replace('nan','')
b=t[t.idea=='base']; ds=sorted(b.day.unique()); rng=np.random.default_rng(3); h=len(ds)//2
D=lambda x:x.groupby('day').cost.apply(lambda v:100*((1+v/100).prod()-1)).reindex(ds).fillna(0); o=D(b); key=lambda x:x.day+'|'+x.m.astype(float).astype(str); bk=key(b); print('days',len(ds),'base trades',len(b),'lost',(b.cost<=0).sum(),'avg',b.cost.mean().round(2),'losing days',(o<0).sum())
for (i,s),n in t[t.idea!='base'].groupby(['idea','setting']):
    v=(D(n)-o).values; q=v[rng.integers(0,len(v),(2000,len(v)))].mean(1); tx=''; nk=key(n)
    if i[0] in '124':
        m=(~bk.isin(nk)).values; c=b.cost.values; k=m.sum(); u=np.array([c[rng.permutation(len(c))[:k]].mean() for _ in range(2000)]); tx=f"| not bought {k} avg {c[m].mean():+.2f} winners {(c[m]>0).sum()} random as good {(u<=c[m].mean()).mean():.2f}"
    if i[0]=='6': a=n[n.side=='again']; tx=f"| added {len(a)} lost {(a.cost<=0).sum()} avg {a.cost.mean():+.2f}"
    if i[0]=='7':
        j=n.assign(k=nk.values).merge(b.assign(k=bk.values)[['k','cost']],on='k',suffixes=('','_o')); w=j[j.why=='CUT']; tx=f"| cut {len(w)} at {w.cost.mean():+.2f}, uncut {w.cost_o.mean():+.2f}, winners lost {(w.cost_o>0).sum()}"
    print(f"{i:12} {s:5} day {v.mean():+.2f} [{np.percentile(q,5):+.2f},{np.percentile(q,95):+.2f}] odd {v[::2].mean():+.2f} even {v[1::2].mean():+.2f} h1 {v[:h].mean():+.2f} h2 {v[h:].mean():+.2f} trade avg {n.cost.mean():+.2f} n {len(n)} lost {(n.cost<=0).sum()} losing days {(D(n)<0).sum()} {tx}")
