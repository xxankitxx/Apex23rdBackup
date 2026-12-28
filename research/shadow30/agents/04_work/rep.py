import pandas as pd,numpy as np,sys; W='D:/ApexOptions/research/shadow30/agents/04_work/'
X=pd.read_pickle(W+'tape.pkl'); import bench30 as Q
def day(x,c): return x.sort_values('t_in').groupby('day')[c].apply(lambda v:((1+v/100).prod()-1)*100)
def cmp(x,a,b):
    ds=sorted(x.day.unique()); z=(day(x,b)-day(x,a)).reindex(ds).values; ch=(x[a]-x[b]).abs()>.01; y=x[ch]
    return f"changed {ch.sum():3} on {y.day.nunique():2} days, sum {(y[b]-y[a]).sum():+7.1f}, better {(y[b]>y[a]).sum()} worse {(y[b]<y[a]).sum()}, L>W {((y[a]<=0)&(y[b]>0)).sum()} W>L {((y[a]>0)&(y[b]<=0)).sum()} | avg {x[a].mean():+.2f}>{x[b].mean():+.2f} | day {z.mean():+.2f} odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f} w/o best {(z.sum()-z.max())/(len(z)-1):+.2f} days +{(z>.01).sum()}/-{(z<-.01).sum()}"
