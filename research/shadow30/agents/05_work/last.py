import pandas as pd,numpy as np
rng=np.random.default_rng(5); g=pd.read_csv('xs.csv',low_memory=False); L=g.l30; b=g[(g.book=='t28_gap')]
def within(n,x,ref):   # shuffle who was refused inside each day
    x=x.assign(r=ref.values); x=x[x.groupby('day').r.transform('nunique')==2]; D=[(z.cost.values,int(z.r.sum())) for _,z in x.groupby('day')]
    if not D: print(n,'no day with both'); return
    k=sum(q for _,q in D); obs=x.cost[x.r].mean(); u=np.array([sum(rng.permutation(v)[:q].sum() for v,q in D)/k for _ in range(3000)])
    print(f"{n:34} days with both {len(D)} refused {k} avg {obs:+.2f} kept {x.cost[~x.r].mean():+.2f} | random drop on the same days avg {u.mean():+.2f}, as good or better {(u<=obs).mean():.2f}")
def allr(n,x,m): 
    v=x.cost.values;k=int(m.sum()); u=np.array([v[rng.permutation(len(v))[:k]].mean() for _ in range(3000)]); print(f"{n:34} refused {k}/{len(v)} winners {(x.cost[m]>0).sum()} avg {x.cost[m].mean():+.2f} kept {x.cost[~m].mean():+.2f} random as good {(u<=x.cost[m].mean()).mean():.2f}")
for bk,e in(('t28_dur20',False),('t28_req',False),('t28_nohigh',True),('t28_cheap',True)):
    s=set(g[g.book==bk].setup)
    for l in(True,False):
        x=b[(b.exp==e)&(b.l30==l)]; m=~x.setup.isin(s)
        if m.any(): allr(f"{bk} {'L30' if l else 'early'} real",x,m); within(f"{bk} {'L30' if l else 'early'} real",x,m)
t=pd.read_csv('two.csv'); t['setting']=t.setting.fillna('').astype(str); B=t[t.idea=='base'].reset_index(drop=True); K=lambda x:x.day+'|'+x.m.astype(str)
for i,s in(('1 slow','20'),('1 slow','30'),('2 room','0.75'),('2 room','1.0'),('6 two','slow20+room1')): within('two-year '+i+' '+s,B,~K(B).isin(K(t[(t.idea==i)&(t.setting==s)])))
m=b.merge(g[g.book=='t28_cheapK'],on='setup',suffixes=('','_o')); m=m[(m.strike!=m.strike_o)&m.l30]; d=m.cost_o-m.cost; dd=d.groupby(m.day).agg(['sum','size']); q=[(lambda i:dd['sum'].values[i].sum()/dd['size'].values[i].sum())(rng.integers(0,len(dd),len(dd))) for _ in range(2000)]
print('cheapK other strike',len(m),'diff',d.mean().round(2),np.percentile(q,[5,95]).round(2),dd.assign(m=dd['sum']/dd['size'])['m'].round(2).to_dict(),'further out',((m.strike_o-m.strike)*np.where(m.rr=='CE',1,-1)>0).sum())
r=pd.read_csv('raw.csv',low_memory=False); print(r[(r.book=='t28_cheapK')&(r.day=='2026-12-22')&(r.time_in=='12:24:31')][['strike','delta_in','why','band_fallback','_reentry_otm','entry']].to_string())
x=set(g[(g.book=='t28_cheap')&g.l30].setup); print('t28_cheap setups',len(x),'in req or nohigh',len(x&(set(g[g.book=='t28_req'].setup)|set(g[g.book=='t28_nohigh'].setup))),'normal same as req',set(g[(g.book=='t28_cheap')&~g.exp].setup)==set(g[(g.book=='t28_req')&~g.exp].setup),'nohigh normal same as gap',set(g[(g.book=='t28_nohigh')&~g.exp].setup)==set(b[~b.exp].setup))
R=pd.read_csv('rules.csv'); print(R.shape,R.groupby(['idea','setting']).agg(d=('new_day_pct','mean'),o=('old_day_pct','mean'),c=('changed_trades','sum')).round(2).to_string())
X=pd.read_csv('x.csv',low_memory=False); X=X[X.l30]; print(X[X.book.isin(['t28_all'])].groupby('fill')[['cost','ret']].mean().round(2)); print(X.groupby('book').ret.mean().round(2).to_dict())
