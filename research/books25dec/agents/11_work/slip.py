import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, pandas as pd, numpy as np
o=pd.read_pickle('spot.pkl'); o=o[(o.day>='2026-11-23')&o.trig.notna()&~((o.day=='2026-12-24')&(o.time<'12:50:33')&(o.time>'12:00:00'))]
o['rk']=o.reason; o.loc[o.full.str.contains('hard stop'),'rk']='HARD_STOP'; o.loc[o.full.str.contains('futures'),'rk']='FUT'
o['lk']=np.where(o.full.str.contains('kept'),'avg','')
o=o.drop_duplicates(['day','key','tin','reason']); r=[]
for t in o.itertuples():
    D=B.day(t.day);k=D.ix[t.k];b=D.bid[k,t.j]; f=min(B.N-1,t.j+int(round(t.delay)))
    r.append((100*(b/t.trig-1),100*(t.out/t.trig-1),100*(D.bid[k,f]/t.out-1)))
o[['bid_v_trig','fill_v_trig','bid_v_fill']]=r
g=o.groupby(['rk','lk']); print(g[['bid_v_trig','fill_v_trig','bid_v_fill','delay']].mean().round(2).join(g.agg(n=('day','size'),days=('day','nunique'),worst=('fill_v_trig','min'))).to_string())
