"""Bid, ask, sizes and last price, second by second, for every extracted trade: from 120 s before the purchase to 1800 s after the sale.
Saved once (small file). No result is computed here."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pickle,numpy as np,time,sys
R='D:/ApexOptions/'; W=R+'research/ui30/doc195/20_work/'; t0=time.time()
T=pickle.load(open(W+'trades2.pkl','rb')); a0,a1=int(sys.argv[1]),int(sys.argv[2])
days=sorted({r['day'] for r in T})[a0:a1]; out={}
for d in days:
    z=np.load(R+f'research/books25dec/px/{d}.npz'); k={str(x):i for i,x in enumerate(z['keys'])}; a=z['a']; g=z['age']; base=int(z['base'])
    for r in T:
        if r['day']!=d: continue
        key=(d,r['key'],round(r['t_in'],1),round(r['t_out'] or r['t_in']+r['hold_s'],1))
        if key in out: continue
        i=int(r['t_in'])-base; j=int(r['t_out'] or r['t_in']+r['hold_s'])-base; lo=max(0,i-120); hi=min(a.shape[1],j+1801); c=k[r['key']]
        out[key]=dict(lo=lo,base=base,i=i,j=j,px=np.asarray(a[c,lo:hi],np.float32),age=np.asarray(g[c,lo:hi],np.float32))
    del a,g,z
pickle.dump(out,open(W+f'paths_{a0:02d}.pkl','wb')); print(len(out),'trades',round(time.time()-t0,1),'s')
