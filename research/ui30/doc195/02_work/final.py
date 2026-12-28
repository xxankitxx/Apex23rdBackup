import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import math,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; H=10; rng=np.random.default_rng(195); R=pd.read_pickle(W+'R.pkl'); A=pd.read_pickle(W+'acct2.pkl')
def cols(v): w,l=v.out>0,v.out<0; r=v.s60<0; g=v.s60>=0; s=l&v.minask.notna(); return [(w&(v['first']<0)).sum(),w.sum(),(l&(v['first']<0)).sum(),l.sum(),(r&l).sum(),r.sum(),(g&l).sum(),g.sum(),(l&(v.hi>=5)).sum(),(l&(v.best<=0)).sum(),(s&(v.cheap==True)).sum(),s.sum(),(s&(v.offset==True)).sum(),(l&(v.mark0<0)).sum(),(w&(v.mark0<0)).sum()]
def stat(t): return np.array([100*t[0]/t[1],100*t[2]/t[3],100*t[0]/t[1]-100*t[2]/t[3],100*t[4]/t[5],100*t[6]/t[7],100*t[8]/t[3],100*t[9]/t[3],100*t[10]/t[11],100*t[12]/t[11]])
N=['1 winners first mark red','1 losers first mark red','1 difference','2 red at 60 s that lost','2 not red that lost','3 losers that reached +5 %','3 losers never green','4 losers with a cheaper ask','4 enough to erase the loss']
for nm,Q in (('all 334',R),('document 282',R[~R.bad]),('repaired 314',R[~R.bad2])):
    T=np.array([cols(v) for _,v in Q.groupby('day')],float); s=stat(T.sum(0)); o=np.array([stat(T[rng.integers(0,len(T),len(T))].sum(0)) for _ in range(5000)]); lo,hi=np.nanquantile(o,[.025,.975],axis=0)
    print('\n'+nm); [print(f'  {n:30} {a:5.1f} %  (95 % by days {b:.0f} to {c:.0f})') for n,a,b,c in zip(N,s,lo,hi)]
L=pd.read_pickle(W+'all.pkl.gz'); wi=np.load(W+'windows.npz')['win_in']; L['i']=np.arange(len(L)); D=L[~(L.trade_age_in.astype(float)>3600)].drop_duplicates(['day','key','t_in'])
def ahead(Q,nm): w=wi[Q.i.values].astype(float); d=100*(w[:,H,0]/Q.entry.values.astype(float)-1); d=d[np.isfinite(d)]; print(f'  {nm:18} n {len(d)}: price at the end of the purchase second against the price paid: mean {d.mean():+.3f} %, typical size {np.abs(d).mean():.3f} %')
print('\nfuture held in the purchase second'); ahead(D,'all'); [ahead(L[L.book==b],b) for b in ('apex_edge','spot_orb45','random_entry')]
fee=lambda q,v: 1.18*(20*math.ceil(q/1755)+v*.0003563)+v*.00003
print('\nthe 8 account purchases with the floor'); tot=0
for r in A[A.tf].itertuples():
    p,e,q=float(r.fill_entry),float(r.entry),int(r.qty); cash=p*q+fee(q,p*q); paid=max(p,e); q2=q
    while q2*paid+fee(q2,q2*paid)>cash+1e-6 and q2>0: q2-=65
    # same sale price; smaller quantity when the cash does not reach. cash = at least what was spent (the true cash is a little higher)
    f=float(r.fill_exit); sell=lambda n: f*n-1.18*(20*math.ceil(n/1755)+f*n*.0003563)-f*n*.0015; n1=sell(q)-p*q-fee(q,p*q); n2=sell(q2)-paid*q2-fee(q2,paid*q2); same=sell(q)-paid*q-fee(q,paid*q); tot+=same-n1
    print(' ',r.day,r.time_in,'booked',round(p,2),'print',e,'->',round(paid,2),'| recorded net',round(float(r.net_rs)),'check',round(n1),'| same quantity',round(same),'| whole lots that still fit',q,'->',q2,round(n2))
print('  difference at the same quantity Rs',round(tot))
