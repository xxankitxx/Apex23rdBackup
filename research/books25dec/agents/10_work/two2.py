import pickle,numpy as np,sys
rng=np.random.default_rng(1)
def bt(d,g):
    u,i=np.unique(g,return_inverse=True); S=np.bincount(i,d); C=np.bincount(i); j=rng.integers(0,len(u),(3000,len(u))); return np.percentile(S[j].sum(1)/C[j].sum(1),[2.5,97.5])
for f in('two.pkl','two_swap.pkl'):
    V,OUT,RN=pickle.load(open(f,'rb')); g=np.array([o[0] for o in OUT]); ex=np.array([o[1] for o in OUT]); N=np.array([o[4] for o in OUT],float); re=np.array([o[1] for o in RN]); Z=np.array([o[2] for o in RN],float)
    for nm,e in(('EXPIRY',True),('OTHER',False)):
        q=ex==e; G=g[q]; u=np.unique(G); odd=np.isin(G,u[::2]); h=G<u[len(u)//2]; Y=N[q,2]; z=Z[re==e]; print('\n',f,nm,'trades',q.sum(),'days',len(u))
        for j,v in enumerate(V):
            x=N[q,j]; d=x-Y
            if j!=2 and not (abs(d)>.01).any(): continue
            lo,hi=bt(d,G) if (abs(d)>.01).any() else (0,0); T=np.sort(d)
            print('%-13s lost %3d mean %+5.2f | vs y %+5.2f (%+.2f to %+.2f) odd %+.2f even %+.2f 1st %+.2f 2nd %+.2f | better %3d worse %3d turned %2d lost winners %2d | rnd %+.2f chg %+.2f'%(v[0] if v[1] is None else v[1],(x<=0).sum(),x.mean(),d.mean(),lo,hi,d[odd].mean(),d[~odd].mean(),d[h].mean(),d[~h].mean(),(d>.01).sum(),(d<-.01).sum(),((Y<=0)&(x>0)).sum(),((Y>0)&(x<=0)).sum(),z[:,j].mean(),(z[:,j]-z[:,2]).mean()))
