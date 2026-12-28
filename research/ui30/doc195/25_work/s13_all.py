"""Agent 25: agent 06's 'all different trades' line by my own route. Every purchase and sale once, saved best bid, my own fee formula."""
import sys; sys.path.insert(0,'D:/ApexOptions/research/ui30/doc195/25_work'); import hdr
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import math, time, sys, numpy as np, pandas as pd; T0=time.time()
sys.stdout.reconfigure(encoding='utf-8'); lo,hi_=int(sys.argv[1]),int(sys.argv[2])
C=pd.read_pickle('cols.pkl.gz'); C['session']=C.session.astype(str); C['key']=C.key.astype(str); C['end']=C.t_out.where(C.t_out.notna(),C.t_in+C.hold_s)
C=C.drop_duplicates(['session','key','t_in','end']); Z="D:/ApexOptions/research/books25dec/px/"; R=[]
for d,X in list(C.groupby("session"))[lo:hi_]:
    z=np.load(Z+d+".npz",allow_pickle=False); K={k:i for i,k in enumerate(map(str,z["keys"]))}; A=z["a"]; G=z["age"]; base=int(z["base"]); cap=3510 if d<"2026-11-02" else 1755; sl={}
    for r in X.sort_values('key').itertuples():
        tf=str(r.true_fill)=='True'; p=float(r.fill_entry) if tf else float(r.entry); s=float(r.fill_exit) if tf else float(r.exit); q=float(r.qty); n=math.ceil(q/cap)
        cost=p*q+1.18*(20*n+p*q*.0003563)+p*q*.00003; res=float(r.net_rs) if tf else s*q-1.18*(20*n+s*q*.0003563)-s*q*.0015-cost
        k=K.get(r.key); hi=best=np.nan
        if k is not None:
            if r.key not in sl: sl={r.key:(np.round(A[k].astype(float),2),G[k]==0)}      # one contract in memory at a time
            w,g=sl[r.key]; i=int(np.floor(r.t_in-base)); j=int(np.floor(r.end-base)); w=w[i+1:j]; g=g[i+1:j]
            ok=g&(w[:,1]>0)&(w[:,3]>=w[:,1])&(w[:,2]>0)&(w[:,4]>0)&(w[:,3]<=w[:,1]*1.05)
            if ok.any(): b=w[ok,1].max(); hi=100*(b/p-1); best=b*q-1.18*(20*n+b*q*.0003563)-b*q*.0015-cost
        R.append((d,r.key,r.t_in,r.end,res,hi,best))
    del A,G,z,sl; print(d,len(R),round(time.time()-T0,1),flush=True)
pd.DataFrame(R,columns="day key t_in end res hi best".split()).to_pickle(f"all_{lo}.pkl")
