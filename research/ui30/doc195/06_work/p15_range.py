import hdr, numpy as np, pandas as pd
D=pd.read_pickle('D.pkl.gz'); D=D[D.st=='seen']; D['hi5']=D.hi.round(5)>=5; days=sorted(D.day.unique()); g=np.random.default_rng(195); W=g.multinomial(len(days),[1/len(days)]*len(days),size=10000)
def share(x):
    v=x.groupby('day').agg(l=('res',lambda r:(r<0).sum()),n=('res','size')).reindex(days,fill_value=0); a=(W@v.l.values)/np.maximum(W@v.n.values,1); return a
R=share(D[(D.book=='random_entry')&D.hi5])
for b in ('apex_edge','spot_orb45','conductor','noise_brk','ts_c20_9y','random_entry'):
    x=D[(D.book==b)&D.hi5]; a=share(x); d=a-R; print(b,f'5 % up: {len(x)}, lost {int((x.res<0).sum())} = {100*(x.res<0).mean():.0f} %, range over whole days {100*np.percentile(a,2.5):.0f} to {100*np.percentile(a,97.5):.0f} % | minus random {100*np.percentile(d,2.5):+.0f} to {100*np.percentile(d,97.5):+.0f}')
for b in ('apex_edge','spot_orb45','conductor','noise_brk','ts_c20_9y','random_entry'):
    x=D[D.book==b]; a=share(x); print('  lost share, all seen',b,len(x),f'{100*(x.res<0).mean():.0f} %, range {100*np.percentile(a,2.5):.0f} to {100*np.percentile(a,97.5):.0f} %')
