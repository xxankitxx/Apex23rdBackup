import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd
W='research/ui30/doc195/02_work/'; F=pd.read_pickle(W+'frames_check.pkl'); V=F.sort_values('acct',ascending=False).drop_duplicates(['day','key','side','t'])
for side in ('buy','sell'):
    z=V[V.side==side]; nx=z.nd_walk.fillna(z.nd_px); e=(100*(nx/z.px-1) if side=='buy' else 100*(z.px/nx-1)); print(side,len(z),'too kind by',round(e.mean(),3),'% give or take',round(1.96*e.std()/np.sqrt(len(e)),2),'(trades taken as independent, two days only)','; from an offer older than the signal' if side=='buy' else '',int((z.basis=='touch').sum()) if side=='buy' else '')
a=F[F.acct&(F.side=='buy')]; print('age of the offer at the 8 account purchases, s',a.d_age.round(2).tolist(),'; basis',a.basis.tolist()); print('last price above the price booked:',int((a['last']>a.px+.001).sum()),'of 8')
R=pd.read_pickle(W+'R.pkl'); A=pd.read_pickle(W+'acct2.pkl'); r=R[R.bad]; print('removed: winners Rs',round(r.out[r.out>0].sum()),'losers Rs',round(r.out[r.out<0].sum()),'| all',round(R.out.sum()),'kept 282',round(R.out[~R.bad].sum()),'repaired',round(R.out[~R.bad2].sum()))
print('red at the purchase itself, difference losers minus winners',round(100*((R.mark0<0)&(R.out<0)).sum()/206-100*((R.mark0<0)&(R.out>0)).sum()/128,1)); g=[v for _,v in R.groupby('day')]; rng=np.random.default_rng(195); T=np.array([[((v.mark0<0)&(v.out<0)).sum(),(v.out<0).sum(),((v.mark0<0)&(v.out>0)).sum(),(v.out>0).sum()] for v in g]); o=[]
for _ in range(5000): t=T[rng.integers(0,len(T),len(T))].sum(0); o.append(100*t[0]/t[1]-100*t[2]/t[3])
print('95 % by days',np.round(np.quantile(o,[.025,.975]),1))
