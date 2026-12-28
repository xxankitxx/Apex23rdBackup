import pickle,numpy as np
rng=np.random.default_rng(1)
for f in('two.pkl','two_swap.pkl'):
    V,O,R=pickle.load(open(f,'rb')); x=[o for o in O if o[1]]; g=np.array([o[0] for o in x]); e=np.array([o[4][4] for o in x]); u,i=np.unique(g,return_inverse=True); S=np.bincount(i,e); C=np.bincount(i); j=rng.integers(0,len(u),(4000,len(u))); print(V[4],'mean',e.mean(),np.percentile(S[j].sum(1)/C[j].sum(1),[2.5,97.5]),'without best ten',(e.sum()-np.sort(e)[-10:].sum())/len(e))
