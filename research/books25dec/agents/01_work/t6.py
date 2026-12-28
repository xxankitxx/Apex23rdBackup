import pandas as pd,numpy as np,sys; sys.path.insert(0,'../..'); import bench as B
o=pd.read_pickle('deg.pkl').dropna(); rng=np.random.default_rng(4)
for u in [('R2',2,30),('R1',2,30),('R2',3,30),('wait',0,30)]:
    c=(o['C',u]-o['C',('base',0,0)])-(o['B',u]-o['B',('base',0,0)]); g=pd.DataFrame(dict(c=c,d=o.day)).groupby('d').c.agg(['sum','count']).to_numpy(); i=rng.integers(0,len(g),(3000,len(g))); q=g[i,0].sum(1)/g[i,1].sum(1); print('rebuild adds to',u,'%+.2f (%+.2f to %+.2f)'%(c.mean(),*np.percentile(q,[2.5,97.5])))
T=B.trades()
for g in('apex_edge','random_entry'):
    x=T[T.book==g].dropna(subset=['dip120']); w=x.real_net>0
    print(g,len(x),'dip120 median winners %.2f losers %.2f | under 2%% cheaper: win %d/%d lose %d/%d'%(x.dip120[w].median(),x.dip120[~w].median(),(x.dip120[w]<=-2).sum(),w.sum(),(x.dip120[~w]<=-2).sum(),(~w).sum()), 'never cheaper than 0.5%:',(x.dip120>-.5).sum(),'of these won',(x.dip120>-.5)[w].sum())
    b=[]
    for r in x.itertuples():
        D=B.day(r.day);k=D.ix[B.key(r)];i=D.sec(r.t_in); b.append((r.entry<D.bid[k,i],r.entry>D.ask[k,i]))
    print('  booked below bid, above ask:',np.sum(b,0))
x=T[T.book=='apex_edge'].copy(); x['tm']=pd.to_datetime(x.t_in+19800,unit='s').dt.strftime('%H:%M:%S'); x['out']=pd.to_datetime(x.t_out+19800,unit='s').dt.strftime('%H:%M:%S')
c='day tm out rr strike ask entry exit prem120 dip30 dip60 dip120 peak_bid real_net reason'.split()
print(x[x.day>='2026-12-15'].sort_values('dip120')[c].round(2).to_string())
r=pd.read_pickle('rows.pkl'); a=r[(r.g=='apex_edge')&(r.kind=='real')]; p=a.pivot(index=['day','i','rr','K'],columns='s',values='net'); q=p[p.index.get_level_values(0)>='2026-12-08'][[('base',0,0),('R1',2,60),('R2',2,60),('R2',2,30),('wait',0,60)]]; print(q.round(1).to_string())
