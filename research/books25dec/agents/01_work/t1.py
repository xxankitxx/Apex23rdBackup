import pandas as pd,numpy as np
d=pd.read_pickle('dip.pkl'); d=d.dropna(subset=['lo300'])
P=d[(d.ep=='SPOT-PULLBACK')|(d.g=='random_entry')]
def ci(x,c):
    g=x.groupby('day')[c].agg(['sum','count']).to_numpy(); r=np.random.default_rng(1); i=r.integers(0,len(g),(3000,len(g))); q=g[i,0].sum(1)/g[i,1].sum(1); return '%+.2f (%+.2f to %+.2f)'%(x[c].mean(),*np.percentile(q,[2.5,97.5]))
for (g,k),x in P.groupby(['g','kind']):
    print(f"{g:18}{k:5} n {len(x):4} days {x.day.nunique()} fall2m {x.fall.mean():+.2f} | lo med "+' '.join(f"{x['lo%d'%h].median():+.2f}" for h in(30,60,120,300))+' | hi med '+' '.join(f"{x['hi%d'%h].median():+.2f}" for h in(30,60,120,300))+' | avg '+' '.join(ci(x,'av%d'%h) for h in(30,60,120,300)))
