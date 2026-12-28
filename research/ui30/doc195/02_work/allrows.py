import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; H=10
L=pd.read_pickle(W+'all.pkl.gz'); w=np.load(W+'windows.npz'); wi=w['win_in']; wo=w['win_out']
last=np.round(wi[:,:,0].astype(float),2); e=L.entry.values.astype(float); tf=(L.true_fill.astype(str)=='True').values
near=np.abs(L.near.values)>1; m1=100*(last[:,H-1]/e-1); m0=100*(last[:,H]/e-1); rep=np.minimum(np.abs(m1),np.abs(m0)); ta=L.trade_age_in.astype(float).values
old=ta>3600; print('rows',len(L),'price flag (document rule)',int(near.sum()),f'= {100*near.mean():.1f} %'); print('of these: exactly the last print of the second before',int((near&(np.abs(last[:,H-1]-e)<.005)).sum()),'; within 1 % of it or of this second',int((near&(rep<=1)).sum()),'; frozen old print',int((near&old).sum()),'; still over 1 %',int((near&(rep>1)&~old).sum()))
print('true-fill rows',int(tf.sum()),'of which flagged',int((near&tf).sum()),'flagged only because of the order-book price',int((near&tf&(rep<=1)).sum()))
print('\nrows bought on a last print more than an hour old, by day:'); q=L[old].assign(off=100*(last[old,H]/e[old]-1)); print(q.groupby('day').agg(rows=('key','size'),books=('book','nunique'),contracts=('key','nunique'),worst_off=('off',lambda v:np.nanmax(np.abs(v))),median_off=('off',lambda v:np.nanmedian(np.abs(v)))).round(1).to_string())
q19=L[(L.day=='2026-10-19')]; o19=old[q19.index]; print('19 Oct rows',len(q19),'frozen',int(o19.sum()),'first/last time',q19[o19].time_in.min(),q19[o19].time_in.max(),'sides',q19[o19].key.str[-2:].value_counts().to_dict())
print('19 Oct frozen: recorded results Rs',round(q19[o19].pnl_rs.astype(float).sum()),'rows with zero result',int((q19[o19].pnl_rs.astype(float)==0).sum()))
x=(rep>1)&~old&np.isfinite(rep); print('\nleft over 1 % after repair and not frozen:',int(x.sum()),'; distinct purchases',L[x].drop_duplicates(['day','key','t_in']).shape[0]); print(pd.Series(rep[x]).describe().round(2).to_dict())
# is the recorded print seen anywhere from 3 s before to 3 s after?
s3=(np.abs(last[:,H-3:H+4]-e[:,None])<.005).any(1); print('of those left over, the exact print appears within 3 s for',int((x&s3).sum()))
same=(np.abs(last[:,H-1]-e)<.005)|(np.abs(last[:,H]-e)<.005); ok=np.isfinite(m0)&~old; print('all rows: recorded print equals the end of this or the last second',round(100*same[ok].mean(),1),'%')
print('\nshare of held seconds with a packet, all rows: mean',round(100*(L.n.sum()/L.opp.sum()),1),'% ; median row',round(100*L.share.median(),1),'% ; rows under 80 %',int((L.share<.8).sum()))
print('by month share kept %',(100*L.groupby(L.day.str[5:7]).n.sum()/L.groupby(L.day.str[5:7]).opp.sum()).round(1).to_dict())
# six rows with no quote
print('\nno eligible quote rows:'); print(L[L.status=='no eligible quote'][['day','book','time_in','key','hold_s','opp','n_carry','age_i','reason']].to_string())
z=L[L.status=='no complete second']; print('no complete second: hold seconds max',round(z.hold_s.max(),2),'reasons',z.reason.astype(str).str[:22].value_counts().head(5).to_dict())
