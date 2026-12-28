import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; R=pd.read_pickle(W+'R.pkl'); A=pd.read_pickle(W+'acct2.pkl'); F=pd.read_pickle(W+'frames_check.pkl'); X=pd.read_csv(W+'exact_2026-12-23.csv')
R['time']=A.time_in; R['cause']=A.cause
print('best trades of all 334:'); print(R.sort_values('out',ascending=False)[['day','time','out','bad','bad2']].head(6).round(0).to_string()); print('worst:'); print(R.sort_values('out')[['day','time','out','bad','bad2']].head(6).round(0).to_string())
t=R.sort_values('out',ascending=False).head(10); print('of the ten best trades the document screen removes',int(t.bad.sum()),'repaired',int(t.bad2.sum())); t=R.sort_values('out').head(10); print('of the ten worst',int(t.bad.sum()),'repaired',int(t.bad2.sum()))
print('cause of the 36:',R.cause[A.f_price].value_counts().to_dict())
b=F[F.acct&(F.side=='buy')]; s=F[F.acct&(F.side=='sell')]; pb=((b.nd_walk-b.px)*b.qty); ps=((s.nd_walk-s.px)*s.qty)
print('account 8: purchases below the next book, Rs',pb.round().tolist(),round(pb.sum()),'| sales below the next book, Rs',ps.round().tolist(),round(ps.sum()),'| both',round(pb.sum()-ps.sum()),'| basis',b.basis.value_counts().to_dict())
V=F.sort_values('acct',ascending=False).drop_duplicates(['day','key','side','t']); z=V[V.side=='buy']; e=100*(z.nd_walk.fillna(z.nd_px)/z.px-1); print('all distinct purchases',len(z),'mean',round(e.mean(),3),'too kind',int((e>.001).sum()),'too harsh',int((e<-.001).sum()))
for d,g in z.groupby('day'): q=100*(g.nd_walk.fillna(g.nd_px)/g.px-1); print('  ',d,len(g),round(q.mean(),3))
print('how long until the next frame: median',round(z.nd_wait.median(),2),'s, 90 %',round(z.nd_wait.quantile(.9),2)); rng=np.random.default_rng(195)
o=z[~z.acct]; eo=100*(o.nd_walk.fillna(o.nd_px)/o.px-1).values; ea=100*(b.nd_walk/b.px-1).values; d=[rng.choice(np.r_[eo,ea],8,replace=False).mean() for _ in range(20000)]; print('eight picked blindly from the 60 average as much as the account (%.2f) in'%ea.mean(),round(100*np.mean(np.array(d)>=ea.mean()),2),'% of draws')
# the pair over all days: how much of the gap was already visible in the last price, how much came after
L=pd.read_pickle(W+'all.pkl.gz'); wi=np.load(W+'windows.npz')['win_in']; L['i']=np.arange(len(L)); L=L[~(L.trade_age_in.astype(float)>600)&L.entry_ask.notna()&L.entry_bid.notna()]
def ci(v,day,n=3000):
    g=[x.values for _,x in pd.Series(np.asarray(v)).groupby(np.asarray(day))]; o=[np.nanmean(np.concatenate([g[q] for q in rng.integers(0,len(g),len(g))])) for _ in range(n)]; return np.round(np.quantile(o,[.025,.975]),2)
for nm,Q in (('pair',L[L.book.isin(['apex_edge','spot_orb45'])]),('Opening range',L[L.book=='spot_orb45']),('Pullback',L[L.book=='apex_edge']),('all',L.drop_duplicates(['day','key','t_in']))):
    a,bb,e1=(Q[c].values.astype(float) for c in ('entry_ask','entry_bid','entry')); m=(a+bb)/2; nx=wi[Q.i.values][:,11,2].astype(float); ok=np.isfinite(nx)&(np.abs(nx/a-1)<.2); lead=100*(e1/m-1)[ok]; tot=100*(nx/a-1)[ok]
    print(f'{nm:14} n {ok.sum()} last price against the middle of the quote {lead.mean():+.2f} % {ci(lead,Q.day.values[ok])}; ask 1-2 s later {tot.mean():+.2f} % {ci(tot,Q.day.values[ok])}; the part that came after {(tot-lead).mean():+.2f} % {ci(tot-lead,Q.day.values[ok])}; last price above the ask {100*np.mean(e1[ok]>a[ok]+.001):.0f} %')
