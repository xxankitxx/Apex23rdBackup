import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench30 as Q, bench as B, pandas as pd, numpy as np
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',200)
T=pd.concat([Q.early(),Q.t30()]); print(list(T.columns)); print(Q.DAYS, Q.L30[0])
T['ti']=pd.to_datetime(T.t_in,unit='s',utc=True).dt.tz_convert('Asia/Kolkata').dt.strftime('%H:%M:%S'); T['to']=pd.to_datetime(T.t_out,unit='s',utc=True).dt.tz_convert('Asia/Kolkata').dt.strftime('%H:%M:%S')
c=['day','book','ti','to','rr','strike','entry','cost','ret','peak_bid','low_bid','reason'] if 'reason' in T else ['day','book','ti','to','rr','strike','entry','cost','ret','peak_bid','low_bid']
for b in ('spot_orb45','orbfade'): print(T[T.book==b][c].to_string())
for b in ('spot_orb45_r002','spot_orb45_r003','spot_orb45_r005'):
    x=T[T.book==b]; o=T[T.book=='spot_orb45']; m=o.merge(x[['day','rr','t_in']],on=['day','rr'],how='left',suffixes=('','_r')); print(b,'missing vs base:',m[m.t_in_r.isna()][['day','rr','cost']].values.tolist())
f=T[T.book=='spot_ft_prem10']; f=f.assign(gross=(0),); 
for nm,x in (('30',f[f.day.isin(Q.L30)]),('16',f[~f.day.isin(Q.L30)])):
    print(nm,Q.card(x),'rule ret',x.ret.mean(),'ask/bid before charges',x.cost.mean()+.3,'days',x.groupby('day').size().describe().to_dict())
    print(x.groupby('reason').cost.agg(['size','mean']) if 'reason' in x else '')
