import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; H=10; rng=np.random.default_rng(195)
L=pd.read_pickle(W+'all.pkl.gz'); wi=np.load(W+'windows.npz')['win_in']; A=pd.read_pickle(W+'acct2.pkl')
L['i']=np.arange(len(L)); ta=L.trade_age_in.astype(float); L=L[~(ta>3600)&L.entry_ask.notna()&L.entry_bid.notna()]
def ci(v,day,n=3000):
    g=[x.values for _,x in pd.Series(np.asarray(v)).groupby(np.asarray(day))]; o=[np.nanmean(np.concatenate([g[z] for z in rng.integers(0,len(g),len(g))])) for _ in range(n)]; return np.quantile(o,[.025,.975])
def m(Q,nm):
    Q=Q.drop_duplicates(['day','key','t_in']); w=wi[Q.i.values].astype(float); a=Q.entry_ask.values.astype(float); b=Q.entry_bid.values.astype(float); e=Q.entry.values.astype(float); mid=(a+b)/2
    lead=100*(e/mid-1); d1=100*(w[:,H+1,2]/a-1); d2=100*(w[:,H+2,2]/a-1); s1=100*(w[:,H+1,1]/b-1); ok=np.isfinite(d1)&(np.abs(d1)<20)
    c=ci(d1[ok],Q.day.values[ok]); hi=ok&(lead>.3); lo=ok&(lead<-.3)
    sl=np.polyfit(lead[ok],d1[ok],1)[0]
    print(f'{nm:34} n {ok.sum():5d} | ask 1-2 s later against the written ask: mean {d1[ok].mean():+.3f} % ({c[0]:+.3f} to {c[1]:+.3f}), 2-3 s {np.nanmean(d2[ok]):+.3f} % | last print over the mid: mean {lead[ok].mean():+.3f} % | when the print is 0.3 % over the mid (n {hi.sum()}): next ask {d1[hi].mean():+.2f} %; 0.3 % under (n {lo.sum()}): {d1[lo].mean():+.2f} % | slope {sl:.2f}')
    return Q,d1,lead,ok
key=L.day+L.book+L.row.astype(str); ak=set(A.day+A.book+A.row.astype(str)); acc=L[key.isin(ak)]
m(acc,'334 account trades'); m(acc[acc.day>='2026-12-23'],'  the 8 with true fills'); m(acc[acc.day<'2026-12-23'],'  the 326 before')
for b in ('apex_edge','spot_orb45','noise_brk','c20_9y','ts_c20_9y','random_entry'): m(L[L.book==b],b)
m(L[L.book.isin(['apex_edge','spot_orb45'])],'the live pair together'); m(L,'every distinct purchase')
T=L[L.true_fill.astype(str)=='True']; print('\ntrue-fill rows',len(T),'distinct purchases',T.drop_duplicates(['day','key','t_in']).shape[0],'basis in',T.fill_in.value_counts().to_dict(),'basis out',T.fill_out.value_counts().to_dict())
Q=T.drop_duplicates(['day','key','t_in']).copy(); w=wi[Q.i.values].astype(float); Q['ask1']=w[:,H+1,2]; Q['ask0']=w[:,H,2]; f=Q.fill_entry.astype(float)
Q['cheap1']=100*(Q.ask1/f-1); Q['vs_last']=100*(f/Q.entry-1); print('distinct true-fill purchases: next ask above the price booked, mean',round(Q.cheap1.mean(),3),'% median',round(Q.cheap1.median(),3),'% ; share dearer',round(100*(Q.cheap1>0).mean()),'% ; n',len(Q),'; 95 % (2 days only, not meaningful by day)')
x=A[A.tf]; Q2=T[(T.day+T.book+T.row.astype(str)).isin(set(x.day+x.book+x.row.astype(str)))]; w=wi[Q2.i.values].astype(float); f=Q2.fill_entry.astype(float).values; a1=w[:,H+1,2]; print('\nthe 8 account true fills: booked',np.round(f,2).tolist(),'\n ask 1-2 s later',np.round(a1,2).tolist(),'\n difference Rs',np.round((a1-f)*Q2.qty.values).tolist(),'sum',round(((a1-f)*Q2.qty.values).sum()),'; recorded net of the 8',round(Q2.net_rs.astype(float).sum()), 'basis',Q2.fill_in.tolist())
wo=np.load(W+'windows.npz')['win_out'][Q2.i.values].astype(float); fx=Q2.fill_exit.astype(float).values; b1=wo[:,H+1,1]; print(' sold at',np.round(fx,2).tolist(),'\n bid 1-2 s later',np.round(b1,2).tolist(),'\n difference Rs',np.round((b1-fx)*Q2.qty.values).tolist(),'sum',round(((b1-fx)*Q2.qty.values).sum()))
