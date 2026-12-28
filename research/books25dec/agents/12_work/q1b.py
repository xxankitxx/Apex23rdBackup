# overshoot of INDEX stops, in points, and what they cost
import sys,warnings;warnings.simplefilter('ignore');sys.path.insert(0,'D:/ApexOptions/research/books25dec');import bench as B,numpy as np,pandas as pd
R=pd.read_pickle('rec.pkl');R=R[R.day.isin(B.days())&R.t_out.notna()&~R.book.str.startswith(('conductor','trial_'))].copy();R['ti']=R.t_in.round();R['to']=R.t_out.round();R['exp']=R.dte_in==0
s=R.reason.astype(str)
F=R[(s=='STOP')&~R.book.str.contains('spot_|edge_|t28|lvl_')].copy();F['lim']=np.where(F.book.str.startswith(('n0','s0')),10,np.where(F.book.str.contains('d20'),20,12));F=F.drop_duplicates(['day','key','ti','to'])
F['pts']=-(F.fut_out-F.fut_in)*F.dir-F.lim
for n,g in list(F.groupby('lim'))+[('exp',F[F.exp]),('not exp',F[~F.exp])]: print('future stop',n,'n',len(g),'days',g.day.nunique(),'beyond by pts mean %.2f median %.2f p90 %.2f'%(g.pts.mean(),g.pts.median(),g.pts.quantile(.9)),'| option at stop: mean %.1f, worst tenth %.1f, under -12 %d, under -15 %d'%(g.ret_pct.mean(),g.ret_pct.quantile(.1),(g.ret_pct<-12).sum(),(g.ret_pct<-15).sum()))
G=R[s.str.startswith('STOP (impulse')|((s=='STOP')&R.book.str.contains('spot_|edge_|t28|lvl_'))].drop_duplicates(['day','key','ti','to']).copy()
o=[]
for d,g in G.groupby('day'):
    D=B.day(d)
    for r in g.itertuples():
        t=int(r.t_out-(r.exit_fill_delay_s if r.exit_fill_delay_s==r.exit_fill_delay_s else 0))-D.base;o.append((r.Index,D.spot[t],np.nanmax(D.spot[t+1:t+4]*r.dir)*r.dir,np.nanmax(D.spot[t+1:t+31]*r.dir)*r.dir))
G=G.join(pd.DataFrame(o,columns=['ix','sp','sp3','sp30']).set_index('ix'))
for n,g in (('impulse start',G[G.reason.str.contains('impulse')]),('12-pt',G[~G.reason.str.contains('impulse')])):
    st=g.stop_spot;print('index stop',n,'n',len(g),'days',g.day.nunique(),'beyond pts mean %.2f median %.2f p90 %.2f'%tuple(f(((st-g.sp)*g.dir)) for f in (np.nanmean,np.nanmedian,lambda x:np.nanpercentile(x,90))),'back above the stop in 3 s %d, by 3+ pts %d, in 30 s %d'%(((g.sp3-st)*g.dir>0).sum(),((g.sp3-st)*g.dir>3).sum(),((g.sp30-st)*g.dir>0).sum()),'option mean %.1f under -12 %d under -15 %d worst %.1f'%(g.ret_pct.mean(),(g.ret_pct<-12).sum(),(g.ret_pct<-15).sum(),g.ret_pct.min()))
