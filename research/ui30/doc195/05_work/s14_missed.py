# The purchases that never came back cheaper within a minute against those that did. Hindsight, descriptive. Days redrawn whole.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np, pandas as pd
W='D:/ApexOptions/research/ui30/doc195/05_work/'; rng=np.random.default_rng(1955)
x=pd.read_pickle(W+'paths.pkl.gz'); a=pd.read_pickle(W+'acct.pkl.gz'); g=x.books.str.split('|')
P=x[(~x.tf)&g.map(lambda s:'apex_edge' in s or 'spot_orb45' in s)]; Rn=x[g.map(lambda s:'random_entry' in s)]
x['ok']=(~x.gap.astype(bool))&(x.near.abs()<=1)&(x.share>=.8)&(x.hole<=10)&(x['first']<=5)
for nm,z in (('account, document screen',a[a.ok]),('live pair, all',P),('random purchases',Rn),('all books, every different trade',x)):
    z=z[z.lows60.notna()].copy(); z['r']=100*z.net/(z.paid*z.qty); z['m']=(z.paid-z.lows60)<=.001; z['w']=z.net>0
    b=z.groupby(['session','m']).agg(s=('r','sum'),n=('r','size'),w=('w','sum')).unstack(fill_value=0); M=np.stack([b['s'][True],b['n'][True],b['w'][True],b['s'][False],b['n'][False],b['w'][False]],1).astype(float)
    S=M[rng.integers(0,len(M),(4000,len(M)))].sum(1); d=S[:,0]/S[:,1]-S[:,3]/S[:,4]; dw=100*(S[:,2]/S[:,1]-S[:,5]/S[:,4]); N,C=z[z.m],z[~z.m]
    print(f"{nm:32s} never cheaper {len(N)}: won {N.w.sum()} ({100*N.w.mean():.0f}%) average {N.r.mean():+.2f}% | cheaper {len(C)}: won {C.w.sum()} ({100*C.w.mean():.0f}%) average {C.r.mean():+.2f}% | gap {N.r.mean()-C.r.mean():+.2f} ({np.nanpercentile(d,2.5):+.2f} to {np.nanpercentile(d,97.5):+.2f}) points, wins {100*(N.w.mean()-C.w.mean()):+.0f} ({np.nanpercentile(dw,2.5):+.0f} to {np.nanpercentile(dw,97.5):+.0f})")
