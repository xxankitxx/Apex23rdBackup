import env,numpy as np,datetime as dt
import bench as B
from apex import greeks,config
from collections import defaultdict
tot=0
for d in B.days():
    D=B.day(d); ks=defaultdict(dict)
    for k,r in D.ix.items():
        p=k.split('|')
        if len(p)==5: ks[(p[2],float(p[3]))][p[4]]=r
    exps=sorted({e for e,_ in ks})
    if not exps: continue
    e=exps[0]; st=sorted(k for x,k in ks if x==e and len(ks[(x,k)])==2)
    if len(st)<2: continue
    st=np.array(st); a=900; z=900+22000
    mid=lambda rr:np.array([np.where((D.bid[ks[(e,k)][rr]]>0)&(D.ask[ks[(e,k)][rr]]>=D.bid[ks[(e,k)][rr]]),(D.bid[ks[(e,k)][rr]].astype(float).round(2)+D.ask[ks[(e,k)][rr]].astype(float).round(2))/2,np.nan) for k in st])
    c,p=mid('CE'),mid('PE'); n=eq=0; firsts=[]
    ag=np.array([[D.age[ks[(e,k)][r]] for r in('CE','PE')] for k in st])
    for i in range(a,z):
        s=round(float(D.spot[i]),2)
        if not s>0: continue
        ok=(ag[:,0,i]<30)&(ag[:,1,i]<30)
        cc=np.where(ok,c[:,i],np.nan)
        w=np.isfinite(cc)&np.isfinite(p[:,i])
        if not w.any(): continue
        # only seconds where the two nearest strikes are on the tape
        if np.sort(abs(st[w]-s))[:2].max()>75 or w.sum()<2: continue
        F=greeks.synthetic_forward(st,cc,p[:,i],s); n+=1
        if F==s: eq+=1; firsts.append(i)
    if n: 
        blind=np.zeros(z+1000,bool)
        for i in firsts: blind[i:i+960]=1
        print(d,'expiry day' if e==d else 'dte %d'%(dt.date.fromisoformat(e)-dt.date.fromisoformat(d)).days,'seconds',n,'exactly equal',eq,'ch_break blind min',round(blind[a:z].sum()/60))
