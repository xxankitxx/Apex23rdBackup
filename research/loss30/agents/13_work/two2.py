import pandas as pd,numpy as np
r=pd.concat([pd.read_pickle('two0.pkl'),pd.read_pickle('two1.pkl')]); rng=np.random.default_rng(1); H=sorted(r.day.unique()); mid=H[len(H)//2]
for (k,n,p),v in r.groupby(['kind','n','p']):
    g=v.groupby('day').stopfirst.agg(['sum','size']).values; i=rng.integers(0,len(g),(2000,len(g))); q=g[i].sum(1); q=q[:,0]/q[:,1]
    print(k,n,p,'trades',len(v),'days',len(g),'stop first %+.2f (%+.2f %+.2f) target first %+.2f | halves %+.2f %+.2f'%(v.stopfirst.mean(),*np.percentile(q,[5,95]),v.targetfirst.mean(),v[v.day<mid].stopfirst.mean(),v[v.day>=mid].stopfirst.mean()))
