import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,numpy as np,pandas as pd
W='D:/ApexOptions/research/loss30/agents/12_work/'; D=pd.read_pickle(W+'e.pkl'); D=D[D.book!='n01_ctl_price_ind'].copy(); rng=np.random.default_rng(8); D['sp']=np.nan; D['x']=False
for d,g in D.groupby('day'):
    z=np.load(f'D:/ApexOptions/data/research/fastlab/{d}.npz'); o=z['opt']; ks=[int(k) for k in z['K']]; ki=np.array([ks.index(k) for k in g.k]); b=o[g.i.values,ki,np.where(g.dir>0,0,1),0].astype(float); D.loc[g.index,'sp']=(g.ask.values/b-1)*100; D.loc[g.index,'x']=bool(z['dte0'])
F=L.facts(); F=F[(F.dte>0)&(F.book!='random_entry')].drop_duplicates('trade')
def bt(x,m,c):
    e=x[c]; g=pd.DataFrame(dict(d=x.day,a=e.where(m),an=m*1.,b=e.where(~m),bn=(~m)*1.)).groupby('d').sum(); f=lambda q:q[...,0]/q[...,1]-q[...,2]/q[...,3]; v=g.values; r=rng.integers(0,len(v),(2000,len(v))); q=f(v[r].sum(1)); ds=sorted(L.L30); od=g.index.isin(ds[::2]); j=[f(np.delete(v,i,0).sum(0)) for i in range(len(v))]
    return 'n %d days %d avg %.2f rest %.2f gap %.2f (%.2f,%.2f) odd %.2f even %.2f, weakest without one day %.2f'%(m.sum(),(g.an>0).sum(),e[m].mean(),e[~m].mean(),f(v.sum(0)),*np.nanpercentile(q,[5,95]),f(v[od].sum(0)),f(v[~od].sum(0)),max(j))
for p,ds in(('last30',L.L30),('early16',L.E16)):
    R=D[(D.rnd>0)&~D.x&D.day.isin(ds)]; print(p,'RANDOM seconds',bt(R,R.sp>=.264,'base')); r=R.assign(e=R.base-R.groupby('day').base.transform('mean')); print(p,'random same day',bt(r,r.sp>=.264,'e'))
    x=F[F.period==p]; print(p,'BOOKS',bt(x,x.spread_pct>=.264,'cost')); q=pd.cut(x.ask,[0,130,170,1e4],labels=False)
    for k in(0,1,2): y=x[q==k]; print('   price band',k,bt(y,y.spread_pct>=.264,'cost'))
    for c in(.23,.264,.30): print('   cut',c,bt(x,x.spread_pct>=c,'cost'))
