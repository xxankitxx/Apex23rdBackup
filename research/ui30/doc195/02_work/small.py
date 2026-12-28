import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; H=10; rng=np.random.default_rng(195)
X=pd.concat([pd.read_csv(f) for f in glob.glob(W+'exact_2026*.csv')]); print('not exact:'); print(X[(X.last_exact-X.entry).abs()>.005].to_string())
L=pd.read_pickle(W+'all.pkl.gz'); w=np.load(W+'windows.npz'); wi=w['win_in']; wo=w['win_out']; A=pd.read_pickle(W+'acct2.pkl')
z=L[L.status.isin(['no complete second','no eligible quote'])]; print('129 rows left out: held at most',round(z.hold_s.max(),2),'s; won before charges',int((z.pnl_rs.astype(float)>0).sum()),'lost',int((z.pnl_rs.astype(float)<0).sum()),'level',int((z.pnl_rs.astype(float)==0).sum()),'| in the account',int(z.index.isin(A.index).sum()))
# sales: which second fits best
print('\nSALES of the 334, last print, share equal at shift -3..+3 and best shift by month'); ex=A.exit.values.astype(float); o=np.round(wo[A.index][:,:,0].astype(float),2)
for m in ('all','10','11','12'):
    q=np.ones(len(A),bool) if m=='all' else (A.day.str[5:7]==m).values; s=[round(100*np.nanmean(np.abs(o[q,H+k]-ex[q])<.005)) for k in range(-3,4)]; print(' ',m,int(q.sum()),s,'best',int(np.argmax(s))-3)
r2=pd.read_csv(W+'sample2000.csv').iloc[:,0].values; S=L.loc[r2]; last=np.round(wi[r2][:,:,0].astype(float),2); e=S.entry.values.astype(float); f=np.abs(S.near.values)>1; m1=np.abs(100*(last[:,H-1]/e-1)); m0=np.abs(100*(last[:,H]/e-1)); old=S.trade_age_in.astype(float).values>3600
print('\n2,000 others: price flag',int(f.sum()),f'= {100*f.mean():.1f} %; exact on the second before',int((f&(m1<.005/ e*100+1e-9)).sum()),'; within 1 % of either second',int((f&(np.minimum(m0,m1)<=1)).sum()),'; frozen',int((f&old).sum()),'; true-fill rows among them',int((S.true_fill.astype(str)=='True').sum()))
fr=S.t_in%1; print('  bought in the first tenth of a second: others',round(100*(fr<.1).mean()),'% account',round(100*((A.t_in%1)<.1).mean()),'% ; account by month',(100*((A.t_in%1)<.1).groupby(A.day.str[5:7]).mean()).round().to_dict())
