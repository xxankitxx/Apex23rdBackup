# Part B: the two live books, different trades, all sessions. Losing trades first. Whole days resampled.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import time, numpy as np, pandas as pd
W='D:/ApexOptions/research/ui30/doc195/05_work/'; T=time.time()
x=pd.read_pickle(W+'paths.pkl.gz')
def has(b): return x.books.str.split('|').map(lambda s:b in s)
x['ok']=(~x.gap.astype(bool))&(x.near.abs()<=1)&(x.share>=.8)&(x.hole<=10)&(x['first']<=5)
rng=np.random.default_rng(1955)
def boot(z,f,n=4000):
    days=z.session.unique(); by=[z[z.session==s] for s in days]; M=np.array([f(q) for q in by],float); pick=rng.integers(0,len(days),(n,len(days))); S=M[pick].sum(1)
    with np.errstate(all='ignore'): r=S[:,0]/S[:,1]
    r=r[np.isfinite(r)]; return np.percentile(r,[2.5,97.5])
def show(nm,z,basis):
    if basis=='book': paid,net=z.paid,z.net
    else:
        z=z[(z.entry_ask>0)&(z.exit_bid>0)]; paid,net=z.entry_ask,z.net_real
    low=z.lows60; q=pd.DataFrame(dict(session=z.session,q=z.qty,paid=paid,net=net,low=low)); q=q[q.low.notna()]
    q['off']=q.paid-q.low; q['ch']=q.off>.001; q['need']=(-q.net/q.q).clip(lower=0); q['en']=q.ch&(q.off>=q.need)
    L=q[q.net<0]; V=q[q.net>0]; tot=len(z)
    print(f"{nm:34s} {basis:6s} all {tot} days {z.session.nunique()} | LOST {len(L)} cheaper {L.ch.sum()} ({100*L.ch.mean():.0f}%) enough {L.en.sum()} ({100*L.en.mean():.0f}%) fall {L.off.median():.2f} need {L.need.median():.2f} | WON {len(V)} cheaper {V.ch.sum()} ({100*V.ch.mean():.0f}%) never {(~V.ch).sum()} | never cheaper: {(~L.ch).sum()} lost {(~V.ch).sum()} won")
    return q
P=x[(has('apex_edge')|has('spot_orb45'))&(~x.tf)]
print('pair: different trades',len(P),'sessions',P.session.nunique(),P.session.min(),P.session.max(),' Pullback',has('apex_edge')[P.index].sum(),'Opening range',has('spot_orb45')[P.index].sum())
print('with a sized offer in the first minute',P.lows60.notna().sum(),' held under a minute',(P.end-P.t_in<60).sum())
out={}
for b in ('book','quotes'):
    out[b]=show('pair, every trade',P,b); show('  pair, document screen',P[P.ok],b)
    show('  Pullback',P[has('apex_edge')[P.index]],b); show('  Opening range',P[has('spot_orb45')[P.index]],b)
    R=x[has('random_entry')]; show('random purchases, every trade',R,b); show('  random, document screen',R[R.ok],b)
    show('all books, every different trade',x,b); show('  all books, document screen',x[x.ok],b)
    show('account, document screen',x[x.acct&x.ok],b)
for b in ('book','quotes'):
    q=out[b]
    for nm,f in (('losers cheaper',lambda z:(z.ch[z.net<0].sum(),(z.net<0).sum())),('losers enough',lambda z:(z.en[z.net<0].sum(),(z.net<0).sum())),('winners cheaper',lambda z:(z.ch[z.net>0].sum(),(z.net>0).sum()))):
        lo,hi=boot(q,f); print(b,nm,f'{100*lo:.0f} to {100*hi:.0f} %')
print(round(time.time()-T,1),'s')
