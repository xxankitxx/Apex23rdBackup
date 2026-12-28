import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q,bench as B,numpy as np,pandas as pd
d=pd.read_pickle('fc.pkl'); d=d[(d.role=='sample')].copy(); d['tag']=d.tag.astype(object).fillna('near'); d['day']=d.day.astype(str); d['first']=d['first'].astype(object); d['st']=d.st.astype(object)
d=d[(d.st=='ok')&d['first'].isin(['T','A','N'])&d.day.isin(Q.L30)]
rng=np.random.default_rng(2)
exe=d[d.tag=='exe'].copy()
exe['T']=(exe['first']=='T')*1.; exe['A']=(exe['first']=='A')*1.
print('usable',len(d),'exe',len(exe),'days',exe.day.nunique())
print('all exe: stated T %.3f real %.3f | stated A %.3f real %.3f'%(exe.pT.mean(),exe['T'].mean(),exe.pA.mean(),exe['A'].mean()))
for c,o in(('pT','T'),('pA','A')):
    exe['b']=pd.cut(exe[c],[0,.1,.2,.3,.4,.5,.6,1]); print(exe.groupby('b',observed=True).agg(n=(o,'size'),days=('day','nunique'),stated=(c,'mean'),real=(o,'mean')).round(3).to_string())
def rg(x,f):
    g=[v for _,v in x.groupby('day')]; s=np.array([f(v) for v in g]); n=np.array([len(v) for v in g]); m=[(lambda i:s[i].sum()/n[i].sum())(rng.integers(0,len(s),len(s))) for _ in range(1500)]; return np.percentile(m,[5,95]).round(3)
exe['real_edge']=exe['T']-exe['A']
exe['eb']=pd.cut(exe.edge,[-1,-.15,-.1,-.05,0,.048,.08,.1,.12,.15,.2,1])
r=exe.groupby('eb',observed=True).agg(n=('edge','size'),days=('day','nunique'),stated=('edge','mean'),real=('real_edge','mean')); r['lo'],r['hi']=zip(*[rg(v,lambda q:q.real_edge.sum()) for _,v in exe.groupby('eb',observed=True)]); print(r.round(3).to_string())
print('by side',exe.assign(s=exe.inst.astype(str).str[-2:]).groupby('s').agg(n=('edge','size'),stated=('edge','mean'),real=('real_edge','mean'),above=('edge',lambda v:(v>=.048).mean())).round(3).to_string())
# pay on the tape: ask 1 s later, +5/-5/300 s on the bid sold 1 s later, 0.30 charges
S=[]
for day,g in exe.groupby('day'):
    D=B.day(day); K={}
    for k in D.keys:
        p=k.split('|')
        if len(p)==5 : K.setdefault(p[3]+'|'+p[4],[]).append((p[2],k))
    for q in g.itertuples():
        e=K.get(str(q.inst)); 
        if not e: S.append(np.nan); continue
        k=D.ix[min(e)[1]]; i=D.sec(q.t)+1
        if not(0<i<B.N-310): S.append(np.nan); continue
        a=D.ask[k,i]
        if not a>0: S.append(np.nan); continue
        w=D.bid[k,i+1:i+302]; x=w[:300]/a-1; h=np.where((x>=.05)|(x<=-.05))[0]; j=h[0] if len(h) else 299
        S.append((w[j+1]/a-1)*100-.3 if w[j+1]>0 else np.nan)
exe=exe.sort_values('day',kind='stable'); exe['pay']=S; print('tape coverage',exe.pay.notna().mean())
z=exe[exe.pay.notna()]
r=z.groupby('eb',observed=True).agg(n=('pay','size'),stated=('edge','mean'),pay=('pay','mean')); r['lo'],r['hi']=zip(*[rg(v,lambda q:q.pay.sum()) for _,v in z.groupby('eb',observed=True)]); r['pay_if_right']=100*.05*r.stated-.30; print(r.round(3).to_string())
for nm,v in(('expiry',z[z.day.isin(['2026-11-17','2026-11-23','2026-12-01','2026-12-08','2026-12-15','2026-12-22'])]),):
    print(nm,v.groupby('eb',observed=True).pay.agg(['size','mean']).round(2).to_string())
u=exe.groupby('day').apply(lambda g:pd.Series(dict(rank=(lambda a,b:(a[:,None]>b[None,:]).mean())(g.edge.values[g['T']==1][:900],g.edge.values[g['A']==1][:900]))),include_groups=False); print('rank, mean of days',u['rank'].mean().round(3),'days over .5',(u['rank']>.5).sum())
exe.to_pickle('exe.pkl')
