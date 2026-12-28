from sim import *
M=pd.read_pickle(W+'M.pkl'); F=M[M.book==FO].copy()
F['ok']=[isinstance(r,str) and r not in BLOCK and not(r in('DIRECTIONAL','BREAKOUT') and rd and rd!=d) for r,rd,d in zip(F.q_regime,F.q_regime_dir,F.d)]
print(F.groupby(['per','ok']).cost.agg(['size','mean','median']),F.groupby('ok').cost.agg(['size','mean']))
print('sigma15 by z floor: trades with sigma>6:',(M.T_sigma15>6).sum(),'>7.5',(M.T_sigma15>7.5).sum(),'of',M.T_sigma15.notna().sum(),'max',M.T_sigma15.max())
k=lambda b:set(zip(M[M.book==b].day,M[M.book==b].t_in.round(1)))
for a,b in ((S4,'m2.5_s0.4'),('m1.5_s0.4','m1.5_s0.4_r003'),('gap3_s0.4','gap5_s0.4')): print(a,b,[(d,dt.datetime.fromtimestamp(t).strftime('%H:%M:%S')) for d,t in sorted(k(a)^k(b)) if d>='2026-11-12'])
print('3 Dec FO',F[F.day=='2026-12-03'][['t_in','q_S','q_S_novol','q_regime','cost']])
print('S coherence: S4 trades by S',M[M.book==S4].groupby(['per',pd.cut(M[M.book==S4].q_S,[.3,.5,.6,1.01])],observed=True).cost.agg(['size','mean']))
for b,d,h in ((S4,'2026-12-08','14:28:58'),(S4,'2026-12-01','12:18:06'),(S4,'2026-12-22','10:04:19'),(S4,'2026-12-08','10:21:35'),(FO,'2026-12-15','09:'),(S4,'2026-11-16','13:53:34')):
    for r in M[(M.book==b)&(M.day==d)].itertuples():
        if not dt.datetime.fromtimestamp(r.t_in).strftime('%H:%M:%S').startswith(h): continue
        D=day(d); i,o=int(r.t_in-D['t_open']),int(r.t_out-D['t_open']); q=D['q'][(int(r.strike),0 if r.rr=='CE' else 1)]; x=(D['f'][i:o+1]-D['f'][i])*r.d
        print(d,b,dt.datetime.fromtimestamp(r.t_in).strftime('%H:%M:%S'),int(r.strike),r.rr,'ask in',q[i,1],'bid out',q[o,0],'best bid',np.nanmax(q[i:o+1,0]),'fut best %.1f worst %.1f'%(np.nanmax(x),np.nanmin(x)),'at out %.1f'%x[-1],dt.datetime.fromtimestamp(r.t_out).strftime('%H:%M:%S'),r.reason,'cost',round(r.cost,1),'trend',r.trd,'prem60',r.prem60,'S',r.q_S,r.q_S_novol,'nifty 60s',r.nifty60)
O=pd.read_csv('ideas_out.csv')
for (a,b),g in O.groupby(['idea','book']):
    x=g.loc[g.odd.idxmax()]; y=g.loc[g.even.idxmax()]; print(a,b,'| odd picks',x.set,'-> even %.2f'%x.even,'| even picks',y.set,'-> odd %.2f'%y.odd,'| early %.2f %.2f'%(x.early,y.early))
