"""Q1: apex_edge against its sisters on the real records."""
import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench30 as Q, bench as B, pandas as pd, numpy as np
T=pd.concat([Q.t30(),Q.early()]);k=['day','rr','strike'];rng=np.random.default_rng(3);L=set(Q.L30)
def pair(a,b):
    A,Z=T[T.book==a],T[T.book==b];u=set();o=[]
    for r in A.itertuples():
        z=Z[(Z.day==r.day)&(Z.rr==r.rr)&(Z.strike==r.strike)&((Z.t_in-r.t_in).abs()<=3)]
        if len(z): q=z.iloc[0];u.add(q.name);o.append((r.day,r.dte,r.cost,q.cost,r.reason,q.reason,r.t_in,r.rr,r.strike,r.hold_min,q.hold_min))
    M=pd.DataFrame(o,columns='day dte a b ra rb t rr K ha hb'.split());oa=A[~A.t_in.isin(M.t)];ob=Z[~Z.index.isin(u)]
    for nm,f in(('30 sessions',lambda x:x.day.isin(L)),('16 early',lambda x:~x.day.isin(L))):
        m=M[f(M)];d=(m.a-m.b).groupby(m.day).sum().values
        if len(d)==0: continue
        i=rng.integers(0,len(d),(4000,len(d)));s=d[i].sum(1)
        print(f"{a} v {b} {nm}: shared {len(m)} avg {m.a.mean():+.2f} v {m.b.mean():+.2f}, sum diff {d.sum():+.0f} (90% {np.percentile(s,5):+.0f} to {np.percentile(s,95):+.0f}) days better {(d>0).sum()} worse {(d<0).sum()} without best 3 days {d.sum()-np.sort(d)[-3:].sum():+.0f}; only {a} {len(oa[f(oa)])} sum {oa[f(oa)].cost.sum():+.0f}; only {b} {len(ob[f(ob)])} sum {ob[f(ob)].cost.sum():+.0f}; expiry diff {(m.a-m.b)[m.dte==0].sum():+.0f} other {(m.a-m.b)[m.dte>0].sum():+.0f}")
    return M[M.day.isin(L)]
for b in('edge_gate_only','edge_gate_trail','edge_bracket_only','spot_pb45','edge_breakout'):
    M=pair('apex_edge',b)
    if b in('edge_gate_only','spot_pb45'):
        M['rb2']=M.rb.str.extract(r'^(\w+)')[0];M['ra2']=M.ra.str.extract(r'^(\w+)')[0];print(M.assign(d=M.a-M.b).groupby(['ra2','rb2'])[['a','b','d']].agg(['size','mean','sum']).round(1).iloc[:,[0,1,4,8]].to_string());M['d']=M.a-M.b;print(M.reindex(M.d.abs().sort_values(ascending=False).index).head(10).assign(t=lambda x:pd.to_datetime(x.t+19800,unit='s').dt.strftime('%H:%M:%S')).drop(columns=['ra2','rb2']).to_string(max_colwidth=45))
x=T[(T.book=='apex_edge')&T.day.isin(L)];y=T[(T.book=='edge_bracket_only')&T.day.isin(L)]
print('exit at target: price 10 min after, against sale',x[x.reason.str.startswith('TARGET')][['after10','after10_end']].mean().round(2).to_dict())
p=T[(T.book=='spot_pb45')&T.day.isin(L)].copy();p['hb']=pd.cut(p.hold_min,[0,15,30,60,120,400]);print(p.groupby('hb',observed=True).cost.agg(['size','mean','sum']).round(1));p['s']=p.reason.str.extract(r'^(\w+)')[0];s=p[p.s=='STOP'];sg=np.where(s.rr=='CE',1,-1)
print('pb45 stops: hold',s.hold_min.median(),'avg',s.cost.mean().round(1),'had +5',(s.peak_bid>=5).sum(),'had +10',(s.peak_bid>=10).sum(),'dte',s.dte.value_counts().to_dict())
