# Control against real purchases; the money in the trades that never came back; how long the cheaper price took.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob, time, numpy as np, pandas as pd
W='D:/ApexOptions/research/ui30/doc195/05_work/'; T=time.time(); rng=np.random.default_rng(1955)
if not os.path.exists(W+'control.pkl.gz'): pd.concat([pd.read_pickle(W+f'c_{p}.pkl.gz') for p in range(8)],ignore_index=True).to_pickle(W+'control.pkl.gz')
c=pd.read_pickle(W+'control.pkl.gz')
def ci(z,v,n=4000):
    m=z.groupby('session')[v].agg(['sum','count']).to_numpy(float); S=m[rng.integers(0,len(m),(n,len(m)))].sum(1); return np.percentile(S[:,0]/S[:,1],[2.5,97.5])
print('--- a cheaper offer for the whole quantity inside the next minute: our purchase against other seconds of the same option')
for nm,z in (('account',c[c.acct]),('live pair',c[c.pair]),('random purchases',c[c['rand']&~c.pair])):
    z=z[z.ch.notna()&z.c_ch.notna()].copy(); z['d']=z.ch-z.c_ch; z['df']=z.fall-z.c_fall; lo,hi=ci(z,'d')
    print(f"{nm:18s} trades {len(z)} | ours {100*z.ch.mean():.0f}% other seconds {100*z.c_ch.mean():.0f}% difference {100*z.d.mean():+.1f} ({100*lo:+.1f} to {100*hi:+.1f}) points | usual fall: ours {z.fall.median():.2f}% others {z.c_fall.median():.2f}% | controls a trade {z.n.median():.0f} | same second in the archive {100*z.ch_arch.mean():.0f}%")
print('--- money, hindsight')
x=pd.read_pickle(W+'paths.pkl.gz'); a=pd.read_pickle(W+'acct.pkl.gz'); g=x.books.str.split('|'); P=x[(~x.tf)&g.map(lambda s:'apex_edge' in s or 'spot_orb45' in s)]
for nm,z in (('account, document screen',a[a.ok]),('account, all',a),('live pair, all',P)):
    z=z[z.lows60.notna()].copy(); z['off']=z.paid-z.lows60; ch=z.off>.001; N=z[~ch]; C=z[ch]
    print(f"{nm:26s} n {len(z)} result {z.net.sum():+,.0f} | never cheaper {len(N)}: lost {(N.net<0).sum()} won {(N.net>0).sum()} result {N.net.sum():+,.0f} winners' money {N.net[N.net>0].sum():+,.0f} | cheaper {len(C)}: lost {(C.net<0).sum()} won {(C.net>0).sum()} result {C.net.sum():+,.0f} | money left if every one of these had caught the very lowest offer {(C.off*C.qty).sum():+,.0f}")
    s=C.t_cheap; print(f"   first cheaper offer after {s.median():.1f} s (usual); lowest after {C.t_low.median():.0f} s; lost ones {C.t_low[C.net<0].median():.0f} s; winners {C.t_low[C.net>0].median():.0f} s; share of the losers' lowest offer in the last 10 s of the minute {100*(C.t_low[C.net<0]>=50).mean():.0f}%")
    pct=100*C.off/C.paid; print(f"   usual fall % of price: losers {pct[C.net<0].median():.2f} winners {pct[C.net>0].median():.2f}")
    # result per rupee paid, never cheaper against cheaper
    r=100*z.net/(z.paid*z.qty); print(f"   average result: never cheaper {r[~ch].mean():+.1f}%  cheaper {r[ch].mean():+.1f}%")
print(round(time.time()-T,1),'s')
