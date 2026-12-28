"""After a 5 % rise: share that still lost, range over whole days redrawn (new code, new seed). The last block of v4_compare.py."""
import hdr, numpy as np, pandas as pd
D=pd.read_pickle('six.pkl'); S={'apex_edge':'Pullback','spot_orb45':'Opening range','conductor':'Live account','noise_brk':'Breakout','ts_c20_9y':'Leader','random_entry':'Compare random'}
days=sorted(D[D.book=='random_entry'].day.unique()); D['up5']=D.hi.round(5)>=5; W=np.random.default_rng(20261225).integers(0,46,(10000,46))
def sh(b):
    x=D[(D.book==b)&D.up5]; l=x.assign(l=x.res<0).groupby('day').l.agg(['sum','size']).reindex(days,fill_value=0).values; a=l[W].sum(1); return 100*a[:,0]/np.maximum(a[:,1],1),100*(x.res<0).mean(),len(x),int((x.res<0).sum())
f=lambda a:'{:.0f} to {:.0f}'.format(*np.percentile(a,[2.5,97.5])); r,rp,rn,rl=sh('random_entry'); print('random',rl,'of',rn,round(rp),'range',f(r))
for b in S:
    if b!='random_entry': a,p,n,l=sh(b); print(S[b],l,'of',n,round(p),'range',f(a),'| minus random',round(p-rp),'range',f(a-r))
