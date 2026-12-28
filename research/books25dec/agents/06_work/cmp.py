import json,numpy as np,pandas as pd; pd.set_option('display.width',230,'display.max_columns',40,'display.max_rows',300)
d=pd.read_pickle('r2.pkl'); rng=np.random.default_rng(6)
def hm(a): return pd.Timestamp(a).timestamp()-19800
for x,y in(('2026-11-13 11:30:00','2026-11-13 12:23:30'),('2026-12-24 12:33:28','2026-12-24 12:50:33'),('2026-12-24 14:48:06','2026-12-24 14:50:31')): d=d[~((d.t_in<hm(y))&(d.t_out>hm(x)))]
for s in range(-3,4): d[f'r{s}']=(d[f'x{s}']/d[f'a{s}']-1)*100-.30
for s in(-1,0,1):
    d[f'n{s}']=(d[f'nx{s}']/d[f'na{s}']-1)*100-.30; d.loc[~(d[f'nage{s}']<=10),f'n{s}']=np.nan
    d[f'nspr{s}']=(d[f'na{s}']/d[f'nb{s}']-1)*100
# C4 (tol) and C5
lvl=np.column_stack([d[f'rich{s}'] for s in(-1,0,1)]); R=np.column_stack([d[f'r{s}'] for s in(-1,0,1)]); S=np.column_stack([d[f'spr{s}'] for s in(-1,0,1)]); idx=np.arange(len(d))
# "cheap by volatility": own iv vs a straight line through neighbours, comparable measure in % of premium
for tol in(0,.5,1.):
    l=np.where(np.isfinite(lvl),lvl,99); b=l.argmin(1); gain=l[:,1]-l[idx,b]; b=np.where((gain>tol)&np.isfinite(lvl[:,1]),b,1); d[f'C4_{tol}']=R[idx,b]; d[f'sw{tol}']=b!=1
b=S.copy(); b[:,1]-=1e-9; b=b.argmin(1); d['C5']=R[idx,b]; d['sw5']=b!=1
# signal moves: only strikes the owner allows (|delta|>=.52)
d.to_pickle('r3.pkl')
def one(x,c,base='r0'):
    y=x[x[c].notna()&x[base].notna()]; 
    if len(y)<8: return None
    z=y[c]-y[base]; G=pd.DataFrame(dict(day=y.day,z=z)).groupby('day').z.agg(['sum','size']).to_numpy(); i=rng.integers(0,len(G),(3000,len(G))); q=G[i].sum(1); q=q[:,0]/q[:,1]
    w0,w1=y[base]>0,y[c]>0
    return dict(n=len(y),days=len(G),base=y[base].mean(),new=y[c].mean(),chg=z.mean(),lo95=np.percentile(q,2.5),hi95=np.percentile(q,97.5),lo99=np.percentile(q,.5),hi99=np.percentile(q,99.5),lost0=(~w0).sum(),lost1=(~w1).sum(),W2L=(w0&~w1).sum(),L2W=(~w0&w1).sum(),odd=z[y.odd==1].mean(),even=z[y.odd==0].mean(),wins=z[w0].mean(),losses=z[~w0].mean())
fam=[('apex_edge',d.books.map(lambda b:'apex_edge' in b)),('spot_orb45',d.books.map(lambda b:'spot_orb45' in b)),('random',d.fams.map(lambda f:'random' in f))]+[(f,d.fams.map(lambda q,f=f:f in q)) for f in('pullback','breakout','council','momentum','forecast','second gen','older','spike')]+[('ALL',d.day!='')]
out=[]
for f,m in fam:
    for dn,dm in(('all',d.exp|True),('expiry',d.exp),('eve',d.dte==1),('other',~d.exp)):
        for c in['r-2','r-1','r1','r2','n0','n-1','n1','C4_0','C4_0.5','C4_1.0','C5']:
            if c[0]=='n' and dn=='all': pass
            r=one(d[m&dm],c)
            if r: out.append(dict(fam=f,when=dn,c=c,**r))
o=pd.DataFrame(out).round(2); o.to_csv('cmp.csv',index=False)
v=o[(o.when!='eve')]; print(v[v.fam.isin(['apex_edge','spot_orb45','random','ALL'])].to_string(index=False))
print(o[(o.when.isin(['expiry','other']))&o.c.isin(['r-1','r1','n0','C4_0.5'])&~o.fam.isin(['apex_edge','spot_orb45','random','ALL'])].to_string(index=False))
print('switch share',d[['sw0','sw0.5','sw1.0','sw5']].mean()); print('next wk spread',d.groupby('exp')[['nspr0','nspr-1','nspr1']].median())
