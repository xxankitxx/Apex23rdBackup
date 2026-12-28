import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench30 as Q, bench as B, pandas as pd, numpy as np
pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',500)
BK=['apex_edge','edge_gate_only','edge_gate_trail','edge_bracket_only','edge_breakout','spot_pb45','spot_pb45_r002']
T=Q.t30(); E=Q.early()
print(len(Q.L30),Q.L30[0],Q.L30[-1],Q.E16[0],Q.E16[-1])
for n,X in(('L30',T),('E16',E)):
    print(n)
    for b in BK+['random_entry']:
        x=X[X.book==b]; c=Q.card(x); mid=(x.net+.51).mean() if len(x) else 0
        print(b,c); print('   gross rec %.2f, net fees-only from mid %.2f, was5 %d lost %d, never+3 %d (sum %.0f)'%(mid,x.net.mean(),(x.peak_bid>=5).sum(),((x.peak_bid>=5)&(x.cost<=0)).sum(),(x.peak_bid<3).sum(),x[x.peak_bid<3].cost.sum()), 'dte0 n %d avg %.2f'%((x.dte==0).sum(),x[x.dte==0].cost.mean()),'sum',round(x.cost.sum(),1))
        r=x.assign(r=x.reason.astype(str).str.extract(r'^(\w[\w-]*(?: \([a-z]+)?)')[0]).groupby('r').cost.agg(['size','mean','sum']).round(1); print('   ',r.to_dict('index'))
D=pd.DataFrame({b:Q.daily(T[T.book==b]).reindex(Q.L30) for b in BK+['random_entry']}).round(1); print(D.to_string())
print('ex best day / best 2 trades share'); 
for b in BK:
    x=T[T.book==b]; s=x.groupby('day').cost.sum(); print(b,'sum',round(s.sum(),1),'best day',s.idxmax(),round(s.max(),1),'worst',s.idxmin(),round(s.min(),1),'best2',round(x.cost.nlargest(2).sum(),1))
