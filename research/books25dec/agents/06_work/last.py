import re,numpy as np,pandas as pd,json; pd.set_option('display.width',200,'display.max_columns',30)
src=open('own.py').read(); i=src.index("def show"); j=src.index("for f in('apex_edge'"); x=pd.read_pickle('own.pkl'); rng=np.random.default_rng(1)
use=x['dd-1']>=.52
for v in 'AG': x[v+'x']=np.where(use&x.exp,x[v+'-1'],x[v+'0'])
exec(src[i:j])
for f in('apex_edge','pullback','breakout','council','random'): show(f,~x.exp,['A2','A1','A-1','A-2'])
show('apex_edge',x.exp|True,['A-2','A-1','A1','A2'])
d=pd.read_pickle('r3.pkl'); d['thin']=d.askq<d.qty; d['nxt']=(d.a0/d.pxask-1)*100; 
import sys; sys.path.insert(0,'../..')
print('orig entry ask vs +1s ask is a0 itself; use tape'); import bench as B
o=[]
for day,g in d.groupby('day'):
    D=B.day(day)
    for r in g.itertuples():
        k=D.ix[f'NIFTY|OPT|{r.day if r.exp else ""}|x'] if 0 else None
        break
    keys={(kk.split('|')[3],kk.split('|')[4]):n for n,kk in enumerate(D.keys) if 'OPT' in kk and len(kk.split('|'))==5}
    for r in g.itertuples():
        n=keys.get((str(r.K),r.rr)); w=D.sec(r.t_in); o.append((r.Index,(D.ask[n,w+1]/D.ask[n,w]-1)*100,(D.ask[n,w+3]/D.ask[n,w]-1)*100,(D.askq[n,w+1])))
q=pd.DataFrame(o,columns=['i','m1','m3','q1']).set_index('i'); d=d.join(q); print(d.groupby('thin')[['m1','m3']].agg(['mean','size']))
print('both ways of thin', d.groupby('thin').spr.mean(), (d.qty/d.askq).median(), (d.askq*5<d.qty).mean())
for b in('apex_edge','spot_orb45'):
    y=d[d.books.map(lambda z:b in z)]; print(b,'thin',y.thin.sum(),len(y)); print(y.sort_values('askq').head(4)[['day','time','K','rr','qty','askq','a0','m1','m3','r0']])
r=d[d.books.map(lambda z:'apex_edge' in z or 'spot_orb45' in z)]; print(r[(r.rich0.abs()>1)][['day','time','K','rr','rich0','r-1','r0','r1','books']].assign(books=lambda z:z.books.str[:1]))
l=d[(d.day>='2026-11-09')&(d.adl<.5 if 'adl' in d else d.dl.abs()<.5)]; print('distinct below .5 since 9 Nov',len(l),l.day.nunique()); 
