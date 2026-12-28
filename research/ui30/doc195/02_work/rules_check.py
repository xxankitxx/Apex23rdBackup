"""Four ways to price an account's purchase, against what the whole quantity would have cost on the first order-book frame AFTER the purchase moment.
Fixed list, no tuning. Second part: the same question on the 592 purchases read packet by packet on four other part-days, split by whether the quote is older than the signal."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; rng=np.random.default_rng(195)
F=pd.read_pickle(W+'frames_check.pkl'); L=pd.read_pickle(W+'all.pkl.gz')
B=F[(F.side=='buy')].merge(L[['day','book','row','entry','entry_bid','entry_ask']],on=['day','book','row']); B=B.sort_values('acct',ascending=False).drop_duplicates(['day','key','t'])
mid=(B.entry_bid+B.entry_ask)/2
P={'as booked today':B.px,'last price when above it':np.maximum(B.px,B.entry),'same, only for "touch"':np.where(B.basis=='touch',np.maximum(B.px,B.entry),B.px),'moved by the last price':B.px+(B.entry-mid)}
nw=B.nd_walk.fillna(B.nd_px).values
print('60 distinct purchases of 23 and 24 Dec; price written minus the whole-quantity cost on the next frame, %  (minus = too kind)')
for nm,m in (('all',np.ones(len(B),bool)),('account 8',B.acct.values),('touch',(B.basis=='touch').values),('sweep',(B.basis=='sweep').values),('without the account',~B.acct.values)):
    print(f' {nm} n {int(m.sum())}'); 
    for k,v in P.items(): e=100*(np.asarray(v)[m]/nw[m]-1); print(f'    {k:28} mean {np.nanmean(e):+.3f}  typical miss {np.nanmean(np.abs(e)):.3f}  worst {np.nanmin(e):+.2f} / {np.nanmax(e):+.2f}')
a=B[B.acct]; f=np.maximum(a.px,a.entry); print('account in Rs: next frame minus booked',round(((a.nd_walk-a.px)*a.qty).sum()),'| next frame minus the floor',round(((a.nd_walk-f)*a.qty).sum()))
X=pd.concat([pd.read_csv(g) for g in glob.glob(W+'exact_2026*.csv')]); X['k']=X.day+X.key+X.t_in.round(3).astype(str); T=L[L.trigger_t.notna()][['day','key','t_in','trigger_t']].copy(); T['k']=T.day+T.key+T.t_in.round(3).astype(str); X=X.join(T.drop_duplicates('k').set_index('k').trigger_t,on='k')
X['old']=X.age_quote>X.t_in-X.trigger_t; X=X[X.next_ask.notna()&((X.next_ask/X.ask-1).abs()<.2)]
def ci(e,d):
    g=[v.values for _,v in pd.Series(e).groupby(np.asarray(d))]; return '' if len(g)<3 else ''
print('\n592 purchases of four part-days, price written minus the next new ask, % (minus = too kind)')
for nm,q in (('all',X),('quote from before the signal',X[X.old]),('quote from after the signal',X[~X.old])):
    m=(q.bid+q.ask)/2; lead=q.entry-m
    for k,v in (('the ask on the screen',q.ask),('last price when above it',np.maximum(q.ask,q.entry)),('moved by the last price',q.ask+lead)):
        e=100*(v/q.next_ask-1); print(f'  {nm:30} n {len(q):3d} {k:26} mean {e.mean():+.3f}  typical miss {e.abs().mean():.3f}')
print('by day, ask on the screen / dearer / moved:'); 
for d,q in X.groupby('day'): m=(q.bid+q.ask)/2; print('  ',d,len(q),[round((100*(v/q.next_ask-1)).mean(),3) for v in (q.ask,np.maximum(q.ask,q.entry),q.ask+q.entry-m)])
