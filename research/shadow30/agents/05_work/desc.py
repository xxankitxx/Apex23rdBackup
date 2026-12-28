import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench30 as Q, pandas as pd
X=pd.read_csv('x.csv',low_memory=False); X=X[X.cost.notna()]
A='t28_d46 t28_gap t28_dur20 t28_core t28_all t28_nohigh t28_req t28_cheap t28_cheapK'.split()
Y=X[X.book.isin(A)]
print(X[X.cost.isna()].groupby('book').size())
for l in (True,False):
  for b in A:
    for e in (True,False):
        z=Y[(Y.book==b)&(Y.exp==e)&(Y.l30==l)&~Y.fill]
        if len(z): c=Q.card(z); print('L30' if l else 'E16',b,'EXPIRY' if e else 'normal',{k:c[k] for k in('days','losing_days','trades','lost','avg','avg_without_best2','day_avg','was10_lost','was10')},'gross %.2f'%z.ret.mean(),'cost %.2f'%(z.ret-z.cost).mean())
z=Y[(Y.book=='t28_gap')&Y.l30]
z=z.assign(rs=z.reason.str.replace(r'[\d\.\-\+,:]+','#',regex=True).str[:40])
print(z.groupby(['exp','rs']).cost.agg(['size','mean','sum']).round(2).to_string())
