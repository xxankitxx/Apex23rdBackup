"""Which price known at the purchase is closest to the ask a second later? Fixed list, four candidates, no tuning."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; H=10; rng=np.random.default_rng(195)
L=pd.read_pickle(W+'all.pkl.gz'); z=np.load(W+'windows.npz'); wi=z['win_in']; wo=z['win_out']; L['i']=np.arange(len(L)); L=L[~(L.trade_age_in.astype(float)>3600)&L.entry_ask.notna()&L.entry_bid.notna()]
def ci(v,day,n=3000):
    g=[x.values for _,x in pd.Series(np.asarray(v)).groupby(np.asarray(day))]; o=[np.nanmean(np.concatenate([g[q] for q in rng.integers(0,len(g),len(g))])) for _ in range(n)]; return np.quantile(o,[.025,.975])
def buy(Q,nm):
    Q=Q.drop_duplicates(['day','key','t_in']); w=wi[Q.i.values].astype(float); a,b,e=(Q[c].values.astype(float) for c in ('entry_ask','entry_bid','entry')); nx=w[:,H+1,2]; ok=np.isfinite(nx)&(np.abs(nx/a-1)<.2)
    print(f'\nBUY {nm}: n {ok.sum()}  (error = price written minus the ask 1-2 s later, % ; minus = too kind to the account)')
    for k,v in (('the ask on the screen (today)',a),('the last print (before 23 Dec)',e),('the dearer of ask and last print',np.maximum(a,e)),('ask moved by the print',a+(e-(a+b)/2))):
        er=100*(v[ok]/nx[ok]-1); c=ci(er,Q.day.values[ok]); print(f'   {k:34} mean {er.mean():+.3f} ({c[0]:+.3f} to {c[1]:+.3f})  typical miss {np.abs(er).mean():.3f}')
def sell(Q,nm):
    Q=Q[Q.exit_bid.notna()&Q.exit_ask.notna()].drop_duplicates(['day','key','t_out','hold_s']); w=wo[Q.i.values].astype(float); a,b,e=(Q[c].values.astype(float) for c in ('exit_ask','exit_bid','exit')); nx=w[:,H+1,1]; ok=np.isfinite(nx)&(nx>0)&(np.abs(nx/b-1)<.2)
    print(f'SELL {nm}: n {ok.sum()}  (error = price written minus the bid 1-2 s later, %; plus = too kind)')
    for k,v in (('the bid on the screen (today)',b),('the cheaper of bid and last print',np.minimum(b,e)),('bid moved by the print',b+(e-(a+b)/2))):
        er=100*(v[ok]/nx[ok]-1); c=ci(er,Q.day.values[ok]); print(f'   {k:34} mean {er.mean():+.3f} ({c[0]:+.3f} to {c[1]:+.3f})  typical miss {np.abs(er).mean():.3f}')
for nm,Q in (('every distinct trade',L),('live pair',L[L.book.isin(['apex_edge','spot_orb45'])]),('Opening range',L[L.book=='spot_orb45']),('Pullback',L[L.book=='apex_edge'])): buy(Q,nm); sell(Q,nm)
