"""Held seconds of the 334 account trades, from 10 s before the purchase to 10 s after the sale: last,bid,bidq,ask,askq,age,spot."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd,math,time
W='research/ui30/doc195/02_work/'; t0=time.time(); S=pd.read_pickle(W+'acct2.pkl'); S['to']=S.t_out.fillna(S.t_in+S.hold_s)
buf=[]; off=[0]; meta=[]
for day,g in S.groupby('day'):
    z=np.load(f'research/books25dec/px/{day}.npz',allow_pickle=False); ix={str(k):i for i,k in enumerate(z['keys'])}; A=z['a']; age=z['age']; base=int(z['base']); sp=A[ix['NIFTY|SPOT'],:,0]; sa=age[ix['NIFTY|SPOT']]
    for r in g.itertuples():
        i=math.floor(r.t_in)-base; j=math.floor(r.to)-base; k=ix[r.key]; a,b=max(0,i-10),min(A.shape[1],j+11)
        buf.append(np.column_stack([A[k,a:b],age[k,a:b],sp[a:b],sa[a:b]]).astype(np.float32)); off.append(off[-1]+b-a); meta.append((r.Index,i,j,a,base))
np.savez_compressed(W+'hold.npz',x=np.concatenate(buf),off=np.array(off),meta=np.array(meta))
print(len(meta),'trades',off[-1],'seconds',round(time.time()-t0,1),'s')
