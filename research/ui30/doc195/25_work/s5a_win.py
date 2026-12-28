"""For every distinct purchase and every distinct sale of all books: the archive's (last, bid, bid units, ask, ask units) at seconds -2..+3 around it."""
import hdr, sys, time, numpy as np, pandas as pd
T=pd.read_pickle('cols.pkl.gz'); T['session']=T.session.astype(str); T['key']=T.key.astype(str); T['end']=T.t_out.where(T.t_out.notna(),T.t_in+T.hold_s)
lo,hi=int(sys.argv[1]),int(sys.argv[2]); days=sorted(T.session.unique())[lo:hi]; Z="D:/ApexOptions/research/books25dec/px/"; out=[]; t0=time.time()
for d in days:
    X=T[T.session==d]; I=X.drop_duplicates(['key','t_in'])[['key','t_in']]; O=X.drop_duplicates(['key','end'])[['key','end']]
    z=np.load(Z+d+".npz",allow_pickle=False); K={k:n for n,k in enumerate(map(str,z["keys"]))}; A=z["a"]; base=int(z["base"]); N=A.shape[1]
    for side,Y,c in (('in',I,'t_in'),('out',O,'end')):
        for k,t in zip(Y.key,Y[c]):
            n=K.get(k)
            if n is None or t!=t: continue
            s=int(np.floor(t-base)); w=np.full((6,5),np.nan,np.float32)
            for r in range(6):
                if 0<=s-2+r<N: w[r]=A[n,s-2+r]
            out.append((d,k,side,t,w.ravel()))
    del A,z; print(d,len(out),round(time.time()-t0,1),flush=True)
F=pd.DataFrame([(d,k,s,t) for d,k,s,t,_ in out],columns=['session','key','side','t']); F=pd.concat([F,pd.DataFrame(np.array([w for *_,w in out]),columns=[f'{c}{r}' for r in range(-2,4) for c in ('l','b','bq','a','aq')])],axis=1)
F.to_pickle(f'near_{lo}_{hi}.pkl.gz',compression={'method':'gzip','compresslevel':1}); print(len(F))
