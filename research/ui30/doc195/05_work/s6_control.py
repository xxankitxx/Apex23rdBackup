# Control E: the same option and quantity at other seconds of the same half hour. Same 60 s look, same rule for a usable second.
import os,sys; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import time, numpy as np, pandas as pd
R='D:/ApexOptions/'; W=R+'research/ui30/doc195/05_work/'; T=time.time(); part,of=int(sys.argv[1]),int(sys.argv[2])
x=pd.read_pickle(W+'paths.pkl.gz'); g=x.books.str.split('|')
x['pair']=(~x.tf)&g.map(lambda s:'apex_edge' in s or 'spot_orb45' in s); x['rand']=g.map(lambda s:'random_entry' in s)
x=x[x.pair|x.acct|x.rand]; days=sorted(x.session.unique())[part::of]; out=[]
for day in days:
    z=np.load(R+f'research/books25dec/px/{day}.npz'); pos={str(k):n for n,k in enumerate(z['keys'])}; A=z['a']; age=z['age']; base=int(z['base']); C={}
    for r in x[x.session==day].itertuples():
        if r.key not in pos: continue
        if r.key not in C:
            v=np.round(A[pos[r.key]].astype(float),2); la,b,bq,a,aq=v.T; C[r.key]=(b,a,aq,(age[pos[r.key]]==0)&np.isfinite(v).all(1)&(b>0)&(a>=b)&(bq>0)&(aq>0)&(a<=1.05*b))
        b,a,aq,ok=C[r.key]; i=int(np.floor(r.t_in))-base; H=int(min(60,r.end-r.t_in)); N=len(ok)
        if H<2: continue
        sized=np.where(ok&(aq>=r.qty),a,np.inf)
        def look(s,p):
            w=sized[s+1:min(s+H,N-1)+1]; m=w.min() if len(w) else np.inf
            return (np.nan,np.nan) if not np.isfinite(m) else (float(m<p-.001),100*(p-m)/p)
        real=look(i,r.entry_ask) if r.entry_ask>0 else (np.nan,np.nan); arch=look(i,a[i]) if 0<=i<N and ok[i] else (np.nan,np.nan)
        ss=[s for s in [*range(i-600,i-59,5),*range(i+60,i+601,5)] if 0<=s<N-61 and ok[s]]; f=[look(s,a[s]) for s in ss]; f=np.array(f,float).reshape(-1,2); f=f[np.isfinite(f[:,0])]
        out.append(dict(session=day,key=r.key,t_in=r.t_in,pair=r.pair,acct=r.acct,rand=r.rand,tf=r.tf,net=r.net,ch=real[0],fall=real[1],ch_arch=arch[0],fall_arch=arch[1],n=len(f),c_ch=f[:,0].mean() if len(f) else np.nan,c_fall=np.median(f[:,1]) if len(f) else np.nan))
    del A,age,C,z
pd.DataFrame(out).to_pickle(W+f'c_{part}.pkl.gz'); print(part,len(days),'days',len(out),round(time.time()-T,1),'s')
