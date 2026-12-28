import pickle,numpy as np,pandas as pd
T=pd.read_pickle('T.pkl'); T['rs']=T.reason.fillna('').str.replace(r'[\(\d].*','',regex=True).str.strip().str[:28]
F=T[T.book.str.contains(r'^(?:n0|s0|fade_switch)')].copy()
print(F.groupby(['book','rs']).agg(n=('real_net','size'),rn=('real_net','mean'),hold=('hold_s','median'),fast5=('hold_s',lambda x:(x<=5).sum())).round(2).to_string())
F['fmove']=(F.fut_in-F.fut_trig_mid)*np.where(F.rr=='CE',1,-1)
print(F.groupby('book').agg(n=('fmove','size'),mean=('fmove','mean'),q90=('fmove',lambda x:x.quantile(.9)),late=('fill_delay_s','median'),days=('day','nunique'),rn=('real_net','mean')).round(2))
F['pq']=[(g or {}).get('stop_px') for g in F.gx]
a=F[F.pq.notna()]; a=a.assign(room=(a.fut_in-a.pq)*np.where(a.rr=='CE',1,-1)); print('thesis stop room at fill',a.groupby('book').room.describe().round(1)); print(a[a.room<=1][['day','book','time_in','fut_in','pq','room','hold_s','rs','real_net']])
for b in('n01_absorb','n02_relax','n06_lead','s01_transmit','s03_recruit','n01_ctl_price','n06_ctl_breadth'):
    g=F[F.book==b]; print(b,pd.DataFrame([{k:(x or {}).get(k) for k in('tp','sl','hold')} for x in g.gx]).describe().loc[['mean','min','max']].round(1).to_dict('list'))
print(F.groupby('book')[['w_hw_fresh_w','w_hwf_fresh_w','w_depth_age_fut']].describe().round(2).to_string())
# points per day trades
print(F.groupby(['book','day']).size().unstack(0).fillna(0).astype(int).to_string())
