import pandas as pd,numpy as np
d=pd.read_pickle('rows.pkl'); rng=np.random.default_rng(1)
g0=d[(d.kind=='real')&(d.s==('base',0,0))].copy(); g0['b']=(g0.i//10); keep=set(g0.drop_duplicates(['g','day','rr','K','b']).n)
d=d[(d.kind!='real')|d.n.isin(keep)]
def ci(x,c):
    g=x.groupby('day')[c].agg(['sum','count']).to_numpy(); i=rng.integers(0,len(g),(2000,len(g))); q=g[i,0].sum(1)/g[i,1].sum(1); return '%+.2f (%+.2f to %+.2f)'%(x[c].mean(),*np.percentile(q,[2.5,97.5]))
G={'Pullback':(d.g=='apex_edge')&(d.kind=='real'),'All pullback entries distinct':None,'random times':(d.kind=='rand')&d.g.isin(['spot_pb45','edge_bracket_only','apex_edge']),'after a fall':(d.kind=='fall')&d.g.isin(['spot_pb45','edge_bracket_only','apex_edge']),'random_entry':(d.g=='random_entry')}
r=d[(d.kind=='real')&(d.ep=='SPOT-PULLBACK')].copy(); r['b']=r.i//10; u=r.drop_duplicates(['day','rr','K','b','s'])
for n,m in G.items():
    x=u if m is None else d[m]
    print('\n',n,len(x[x.s==('base',0,0)]),x.day.nunique())
    for s in [('R4',1,60),('R4',2,60),('R4',3,60),('R3',.5,60),('R3',1,60),('R2',1,60),('R2',2,60),('R2',3,120),('R5',0,15),('wait',0,30),('wait',0,60),('wait',0,120)]:
        y=x[(x.s==s)&x.dp.notna()]; print(f"  {str(s):15} price paid against ask at signal {ci(y,'dp')}  median wait {y.wait.median():.0f} s")
    for s in [('R1',a,t) for a in(1,2,3) for t in(30,60,120)]:
        y=x[x.s==s]; print(f"  {s} filled {100*y.dp.notna().mean():.0f}%",end=' |')
print()
# apex_edge misses
a=d[(d.g=='apex_edge')&(d.kind=='real')]; b=a[a.s==('base',0,0)].set_index('n'); T=pd.read_csv('../../trades_tape.csv',usecols=['t_in'])
w=a[a.s==('R1',2,60)].set_index('n'); w1=a[a.s==('R1',1,60)].set_index('n'); print(b.net.describe())
def tm(i): i=int(i)+32400; return f"{i//3600:02}:{i%3600//60:02}:{i%60:02}"
x=b.assign(net2=w.net,why2=w.why,p2=w.dp,w2=w.wait,net1=w1.net,why1=w1.why); x['tm']=x.i.map(tm)
print(x[x.net>=15][['day','tm','rr','K','net','why','why1','net1','why2','w2','p2','net2']].round(2).to_string())
print(x[(x.net>0)!=(x.net2>0)][x.why2!='SKIP'][['day','tm','rr','K','net','why','why2','w2','p2','net2']].round(2).to_string())
