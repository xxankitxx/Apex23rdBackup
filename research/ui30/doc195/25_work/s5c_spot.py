import hdr, sys, time, numpy as np, pandas as pd
T=pd.read_pickle('cols2.pkl.gz'); T['session']=T.session.astype(str); X=T.drop_duplicates(['session','t_in'])[['session','t_in']]
lo,hi=int(sys.argv[1]),int(sys.argv[2]); Z="D:/ApexOptions/research/books25dec/px/"; out=[]
for d in sorted(X.session.unique())[lo:hi]:
    z=np.load(Z+d+".npz",allow_pickle=False); K=list(map(str,z["keys"])); n=K.index('NIFTY|SPOT'); L=z["a"][n,:,0].copy(); base=int(z["base"]); del z
    for t in X[X.session==d].t_in:
        s=int(np.floor(t-base)); out.append((d,t,*[float(L[s+k]) if 0<=s+k<len(L) else np.nan for k in (-1,0,1,2)]))
pd.DataFrame(out,columns=['session','t_in','s_1','s0','s1','s2']).to_pickle(f'spot_{lo}.pkl'); print(len(out))
