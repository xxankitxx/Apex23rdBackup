"""My own path measures for every row, from the document's words (lines 47-53). Also keeps last/bid/ask/age in the 21 seconds
round each purchase and sale, so the alignment study needs no second pass over the archive."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,math,time,sys,numpy as np,pandas as pd
W='research/ui30/doc195/02_work/'; t0=time.time(); H=10
use=['day','book','row','key','t_in','t_out','hold_s','qty','entry','fill_entry','true_fill']
L=pd.concat([pd.read_csv(f,usecols=use,low_memory=False) for f in sorted(glob.glob(W+'ledger_2026*.csv'))],ignore_index=True)
L['paid']=np.where(L.true_fill.astype(str)=='True',L.fill_entry,L.entry).astype(float)
L['to']=L.t_out.fillna(L.t_in+L.hold_s)
n=len(L); out={c:np.full(n,np.nan) for c in 'opp n n_carry share gap_long near first_s first_bid first_ask first_bq bid_i ask_i last_i age_i'.split()}
st=np.array(['']*n,dtype=object)
win_in=np.full((n,2*H+1,4),np.nan,np.float32); win_out=np.full((n,2*H+1,4),np.nan,np.float32)
for day,g in L.groupby('day'):
    p=f'research/books25dec/px/{day}.npz'
    if not os.path.exists(p): st[g.index]='no archive'; continue
    z=np.load(p,allow_pickle=False); ix={str(k):i for i,k in enumerate(z['keys'])}; A=z['a']; age=z['age']; base=int(z['base']); N=A.shape[1]
    A=np.round(A.astype(np.float64),2)
    ok={}
    for r in g.itertuples():
        k=ix.get(r.key); q=r.Index
        if k is None: st[q]='no contract'; continue
        if k not in ok:
            l,b,bq,a,aq=A[k].T
            with np.errstate(invalid='ignore'):
                two=(b>0)&(a>=b)&(bq>0)&(aq>0)&(a<=b*1.05)
            ok[k]=(np.flatnonzero(two&(age[k]==0)),two)
        T,two=ok[k]; i=math.floor(r.t_in)-base; j=math.floor(r.to)-base
        a0,a1=np.searchsorted(T,[i+1,j]); x=T[a0:a1]; out['opp'][q]=max(0,j-i-1)
        out['n_carry'][q]=two[i+1:max(i+1,j)].sum()
        if 0<=i<N:
            out['last_i'][q],out['bid_i'][q],out['ask_i'][q]=A[k,i,0],A[k,i,1],A[k,i,3]; out['age_i'][q]=age[k,i]; out['near'][q]=100*(A[k,i,0]/r.paid-1)
        for c,w in ((i,win_in),(j,win_out)):
            s0,s1=max(0,c-H),min(N,c+H+1)
            if s1>s0: w[q,s0-(c-H):s1-(c-H)]=np.column_stack([A[k,s0:s1,0],A[k,s0:s1,1],A[k,s0:s1,3],age[k,s0:s1]])
        if not len(x): st[q]='no complete second' if j<=i+1 else 'no eligible quote'; continue
        st[q]='observed'; out['n'][q]=len(x); out['share'][q]=len(x)/out['opp'][q]; out['gap_long'][q]=int(np.max(np.diff(np.r_[i,x,j]))-1)
        out['first_s'][q]=x[0]+base+1-r.t_in; out['first_bid'][q]=A[k,x[0],1]; out['first_ask'][q]=A[k,x[0],3]; out['first_bq'][q]=A[k,x[0],2]
for c,v in out.items(): L[c]=v
L['status']=st
L.to_pickle(W+'paths.pkl'); np.savez_compressed(W+'windows.npz',win_in=win_in,win_out=win_out)
print(n,'rows',L.day.nunique(),'days with rows'); print(L.status.value_counts().to_string()); print('clock: no stored sale time',int(L.t_out.isna().sum())); print(round(time.time()-t0,1),'s')
