import sys,os,time,re; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
import math
cd=lambda x:.5*(1+math.erf(x/1.4142135623730951))
W='D:/ApexOptions/research/loss30/agents/18_work/m/'; os.makedirs(W,exist_ok=True); t0=time.time(); B=L.B
F=L.facts(); F=F.drop_duplicates('trade')[['trade','day','rr','strike','expiry','t_in','t_out','dte']]
def iv(p,f,k,T,c):
    if not(p>0 and f>0 and T>0): return np.nan
    lo,hi=.01,3.
    for _ in range(18):
        s=(lo+hi)/2; v=s*T**.5; d=math.log(f/k)/v+v/2; x=f*cd(d)-k*cd(d-v)
        if not c: x-=f-k
        lo,hi=(s,hi) if x<p else (lo,s)
    return s*100 if .011<s<2.99 else np.nan
def one(d,g):
    z=np.load(B.H+f'px/{d}.npz'); keys=[str(k) for k in z['keys']]; a=z['a']; base=int(z['base']); ix={k:i for i,k in enumerate(keys)}
    ltp,bid,ask=a[:,:,0],a[:,:,1],a[:,:,3]; S=ltp[ix['NIFTY|SPOT']]; ok=(bid>0)&(ask>=bid); mid=np.where(ok,(bid+ask)/2,np.nan); N=mid.shape[1]
    E=g.expiry.iloc[0]; O={}
    for k in keys:
        q=k.split('|')
        if len(q)==5: O[(q[2],int(q[3]),q[4])]=ix[k]
    par={}
    for e in {q[0] for q in O}:
        ks=[k for (x,k,r) in O if x==e and r=='CE' and (e,k,'PE') in O]
        par[e]={k:mid[O[e,k,'CE']]-mid[O[e,k,'PE']]+k for k in ks}
    allf={e:np.nanmedian(np.array(list(v.values())),0) if v else np.full(N,np.nan) for e,v in par.items()}
    oth={}
    def other(e,k):
        if (e,k) not in oth:
            v=[x for q,x in par[e].items() if q!=k]; oth[e,k]=np.nanmedian(np.array(v),0) if v else np.full(N,np.nan)
        return oth[e,k]
    def med(x):
        x=x[np.isfinite(x)]; return np.median(x) if len(x)>=60 else np.nan
    rng=np.random.default_rng(int(d.replace('-',''))); R=[]
    def meas(r,i,z_,kind):
        e,K,rr=r.expiry,int(r.strike),r.rr; j=O.get((e,K,rr)); sd=1 if rr=='CE' else -1; op='PE' if rr=='CE' else 'CE'
        if j is None or not(960<i<N-200) or z_<=i or not ok[j,i] or not bid[j,min(z_,N-1)]>0: return
        z_=min(z_,N-1); m=mid[j,i]; w=slice(max(901,i-600),i); f=lambda k,t:B and mid[O[e,k,rr],t] if (e,k,rr) in O else np.nan; q=dict(trade=r.trade,kind=kind,day=d,rr=rr,strike=K,i=i,z=z_,ask=ask[j,i],mid=m)
        q['cost']=(bid[j,z_]/ask[j,i]-1)*100-.3; q['run60']=(ltp[j,i]/ltp[j,i-60]-1)*100; q['avg10']=(ltp[j,i]/np.nanmean(ltp[j,w])-1)*100; q['spread']=(ask[j,i]-bid[j,i])/m*100
        T=lambda t:(max(0,r.dte)*86400+23400+300-t+0.)/31536000
        fw=allf.get(e); 
        if fw is not None: q['ivjump']=iv(m,fw[i],K,T(i),sd>0)-iv(mid[j,i-300],fw[i-300],K,T(i-300),sd>0) if i>1210 else np.nan; bs=fw-S if False else None; q['lead']=sd*((fw[i]-S[i])-med(fw[w]-S[w]))/m*100
        if K in par.get(e,{}):
            x=par[e][K]; o=other(e,K); q['local']=sd*((x[i]-o[i])-med(x[w]-o[w]))/m*100; q['fairgap']=(ask[j,i]-(mid[O[e,K,op],i]+sd*(o[i]-K)))/m*100
        lo,hi=O.get((e,K-50,rr)),O.get((e,K+50,rr))
        if lo is not None and hi is not None: x=mid[j,w]-(mid[lo,w]+mid[hi,w])/2; q['smile']=((m-(mid[lo,i]+mid[hi,i])/2)-med(x))/m*100
        A,Z=(lo if lo is not None else j),(hi if hi is not None else j)
        if A!=Z:
            dl=(mid[Z,i]-mid[A,i])/(50*((lo is not None)+(hi is not None))); dl=-dl; dl=(np.clip(dl,.02,1) if sd>0 else np.clip(dl,-1,-.02)); q['delta']=dl; q['unexp']=((m-mid[j,i-60])-dl*(S[i]-S[i-60]))/m*100
        for h in (30,60,120): q[f'w{h}']=(bid[j,z_]/ask[j,i+h]-1)*100-.3 if i+h<z_ and ask[j,i+h]>0 else np.nan
        for x in (1,2,3):
            t=np.flatnonzero(ask[j,i+1:min(i+61,z_)]<=ask[j,i]*(1-x/100)); q[f'l{x}']=(bid[j,z_]/ask[j,i+1+t[0]]-1)*100-.3 if len(t) and ask[j,i+1+t[0]]>0 else np.nan
        for nm,k in (('in',K-50*sd),('out',K+50*sd)):
            n=O.get((e,k,rr))
            if n is None or not ok[n,i] or not bid[n,z_]>0: continue
            q['c_'+nm]=(bid[n,z_]/ask[n,i]-1)*100-.3; 
            if k in par[e]: q['fg_'+nm]=(ask[n,i]-(mid[O[e,k,op],i]+sd*(other(e,k)[i]-k)))/mid[n,i]*100
        t=ask[j,i:min(i+121,z_+1)]; q['dip']=(np.nanmin(t)/ask[j,i]-1)*100; pk=bid[j,i:z_+1]; q['peak']=(np.nanmax(pk)/ask[j,i]-1)*100
        R.append(q)
    for r in g.itertuples():
        i,z1=int(r.t_in)-base,int(r.t_out)-base; meas(r,i,z1,'book'); h=min(z1-i,7200); meas(r,int(rng.integers(1500,max(1501,min(21600,23000-h)))),0,'x') if False else None
        i2=int(rng.integers(1500,max(1600,22800-h))); meas(r,i2,i2+h,'random')
    X=pd.DataFrame(R); X[X.select_dtypes('float64').columns]=X.select_dtypes('float64').astype('float32'); X.to_pickle(W+d+'.pkl'); return len(X)
for d,g in F.groupby('day'):
    if os.path.exists(W+d+'.pkl'): continue
    if time.time()-t0>205: print('more to do'); break
    t=time.time(); print(d,len(g),one(d,g),round(time.time()-t,1),flush=True)
