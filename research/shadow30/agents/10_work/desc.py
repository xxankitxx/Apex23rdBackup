from com import *
M=pd.read_pickle(W+'M.pkl')
F=M[M.book==FO]; k=F[F.trd>=20]
for p in('L30','E16'):
    x=k[k.per==p]; o=F[F.per==p]; print(p,Q.card(x)); print('   daily all',Q.daily(o).mean(),'kept',Q.daily(x).mean(),'gross/trade',x.ret.mean())
k=k.assign(ok=[isinstance(r,str) and r not in BLOCK and not(r in('DIRECTIONAL','BREAKOUT') and rd and rd!=d) for r,rd,d in zip(k.q_regime,k.q_regime_dir,k.d)])
print(k.groupby(['per','ok']).cost.agg(['size','mean','median'])); print(k.groupby(['per','dte']).cost.agg(['size','mean'])); print(k[k.per=='L30'].nlargest(6,'cost')[['day','rr','strike','cost','trd','q_S','q_regime']])
a=M[M.book==TR]; print('trend book vs filter',len(a),sorted(set(M[(M.book==S5)&(M.trd>=20)].t_in)-set(a.t_in))[:3])
# before-cost, by book; expiry/other; best trades share; gave back
for b in M.book.unique():
    x=M[(M.book==b)&(M.per=='L30')]; e=x[x.dte==0]; o=x[x.dte!=0]
    print(f"{b:20s} n {len(x):3d} lost {int((x.cost<=0).sum()):3d} gross {x.ret.mean():+.2f} cost {x.cost.mean():+.2f} | expiry {len(e)} {e.cost.mean():+.2f} other {len(o)} {o.cost.mean():+.2f} | without best2 {(x.cost.sum()-x.cost.nlargest(2).sum())/max(1,len(x)-2):+.2f} | 8 Dec {x[x.day=='2026-12-08'].cost.sum():+.1f} | losers never up 3%: {int(((x.cost<=0)&(x.peak_bid<3)).sum())} | up5 lost {int(((x.cost<=0)&(x.peak_bid>=5)).sum())} | hold med {x.hold_min.median():.1f} | trail {int(x.reason.str.startswith('TRAIL').sum())} stop {int(x.reason.str.startswith('STOP').sum())} void {int(x.reason.str.contains('VOID').sum())}")
# distinct moments
m=M[~M.book.isin([FO,'random_entry'])]; 
for p in ('L30','E16'):
    z=m[m.per==p].sort_values('t_in'); g=0; last=('',0,0); 
    for r in z.itertuples():
        if (r.day,r.episode)!=last: pass
    print(p,'episodes',z.drop_duplicates(['day','episode']).shape[0],'days',z.day.nunique(),'distinct trades',z.drop_duplicates(['day','rr','strike','t_in','t_out']).shape[0])
