import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
B=L.B; rng=np.random.default_rng(6)
f=pd.read_pickle('D:/ApexOptions/research/shadow30/agents/13_work/fc.pkl')[['day','t','inst','role','edge','edge_cal']]; print(f.role.value_counts().to_dict(),f.day.nunique())
f['day']=f.day.astype(str); f['inst']=f.inst.astype(str); R=[]
for d,g in f.groupby('day'):
    if d not in L.ALL: continue
    D=B.day(d); ks=[k for k in D.keys if k.startswith('NIFTY|OPT|')]; exp=min([k.split('|')[2] for k in ks if k.split('|')[2]>=d]); g=g.sort_values('t')
    for inst,q in g[g.role=='sample'].groupby('inst'):
        k=D.ix.get(inst) if inst.startswith('NIFTY') else D.ix.get(f"NIFTY|OPT|{exp}|{int(float(inst.split('|')[0]))}|{inst.split('|')[1]}")
        if k is None: continue
        i=(q.t.values-D.base).astype(int); ok=(i>60)&(i<24000); i=i[ok]; q=q[ok]; a,b=D.ask[k],D.bid[k]
        with np.errstate(all='ignore'): bu=(a[i]+b[i])/(a[i-30]+b[i-30])*100-100
        m=(bu>=4)&(a[i+1]>0)&(b[i]>0)&(b[i-30]>0)
        for ii,e,ec,u,role in zip(i[m],q.edge.values[m],q.edge_cal.values[m],bu[m],q.role.astype(str).values[m]):
            s=ii+1; bb=np.where(b[s+1:s+301]>0,b[s+1:s+301],np.nan); r=(bb/a[s]-1)*100; h=np.nan_to_num((r>=5)|(r<=-5)); j=int(h.argmax()) if h.any() else 299; z=b[s+2+j]; z=z if z>0 else bb[j]
            R.append((d,inst,ii,role,e,ec,u,(z/a[s]-1)*100-.3,d==(inst.split('|')[2] if inst.startswith('NIFTY') else exp)))
r=pd.DataFrame(R,columns='day inst i role edge cal burst cost exp'.split()); r=r.sort_values(['day','inst','i']); r['blk']=r.i//60; r.to_pickle('fcb.pkl')
def sh(n,q):
    if len(q)<10: print(n,len(q)); return
    v=q.groupby('day').cost.agg(['sum','size']); o=v.values; i=rng.integers(0,len(o),(3000,len(o))); k=o[i].sum(1); k=k[:,0]/k[:,1]; dl=L.L30[::2]; od=q.day.isin(dl); b=v['sum'].idxmax()
    print(n,'n',len(q),'minutes',q.groupby(['day','inst','blk']).ngroups,'days',len(v),'losing days',int((v['sum']<=0).sum()),'lost %d%%'%(100*(q.cost<=0).mean()),'avg %+.2f (%+.2f %+.2f) odd %+.2f even %+.2f nobest %+.2f'%(q.cost.mean(),*np.percentile(k,[5,95]),q[od].cost.mean(),q[~od].cost.mean(),q[q.day!=b].cost.mean()))
s=r; print(r.role.value_counts().to_dict())
for u in (4,5,6,8):
    for lo,hi in((-9,-.05),(-.05,0),(0,.048),(.048,.1),(.1,9),(.048,9)): sh(f'up {u} %, edge {lo} to {hi}',s[(s.burst>=u)&(s.edge>=lo)&(s.edge<hi)].drop_duplicates(['day','inst','i']))
q=s[(s.burst>=6)&(s.edge>=.048)]; print(q.groupby('day').cost.agg(['size','mean']).round(1).T.to_string()); print(q.groupby([q.inst.str[-2:],'exp']).cost.agg(['size','mean']))
