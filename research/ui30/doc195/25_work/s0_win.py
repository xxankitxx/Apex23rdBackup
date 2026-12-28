"""Small extract: for each of the account's 334 trades, the archive's quotes from 3 s before the purchase to 3 s after the sale."""
import hdr, json, math, pickle, numpy as np
T=json.load(open("acct_screen.json")); Z="D:/ApexOptions/research/books25dec/px/"; W=[]
for d in sorted({t["d"] for t in T}):
    z=np.load(Z+d+".npz",allow_pickle=False); K={k:i for i,k in enumerate(map(str,z["keys"]))}; A=z["a"]; G=z["age"]
    for n,t in enumerate(T):
        if t["d"]!=d: continue
        i=int(math.floor(t["t_in"]-t["base"])); j=int(math.floor(t["t_in"]+t["hold"]-t["base"])); s=max(0,i-3); e=min(A.shape[1],j+4); k=K[t["key"]]
        W.append((n,i,j,s,np.array(A[k,s:e],dtype=np.float32),np.array(G[k,s:e])))
    del A,z,G
pickle.dump((T,W),open("win.pkl","wb"),protocol=4); print(len(W),sum(w[4].nbytes for w in W)/1e6,"MB")
