"""Agent 25: the index at each purchase and each sale (interpolated inside its second) and at the end of the next second. One pass over the archive."""
import hdr, sys, time, numpy as np, pandas as pd
T0=time.time(); C=pd.read_pickle('cols.pkl.gz'); C['session']=C.session.astype(str); C['end']=C.t_out.where(C.t_out.notna(),C.t_in+C.hold_s); Z="D:/ApexOptions/research/books25dec/px/"; out=[]
for d,X in C.groupby('session'):
    z=np.load(Z+d+".npz",allow_pickle=False); n=list(map(str,z["keys"])).index('NIFTY|SPOT'); S=z["a"][n,:,0].astype(float); b0=int(z["base"]); del z
    for side,c in (('in','t_in'),('out','end')):
        t=np.unique(X[c].dropna().values.astype(float)); s=np.floor(t-b0).astype(int); f=t-b0-s; ok=(s>1)&(s+1<len(S)); t,s,f=t[ok],s[ok],f[ok]
        out.append(pd.DataFrame(dict(session=d,side=side,t=t,now=(1-f)*S[s-1]+f*S[s],nxt=S[s+1])))
    print(d,round(time.time()-T0,1),flush=True)
pd.concat(out).to_pickle('spot_both.pkl')
