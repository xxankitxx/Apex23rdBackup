"""Random moments: the option the engine's rule would buy, its Greeks, the Lab's learned volatility response, and the prices 5 to 20 minutes on."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",APEX_PORT="8921")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,math,sys,time,json,pickle
from collections import deque
from datetime import datetime
import numpy as np
from scipy.special import ndtr
sys.path.insert(0,'D:/ApexOptions')
from apex import config,greeks
from apex.forecast_lab import clock as CK
from apex.forecast_lab.core import Lab,band_for,pick,SPY
X=sys.argv[1];HS=(60,120,180,240);N=4501;SEED=195021
def b76(F,K,T,s,call):
    T=np.maximum(T,1e-9);sT=np.maximum(s*np.sqrt(T),1e-6);d1=np.log(F/K)/sT+sT/2;c=F*ndtr(d1)-K*ndtr(d1-sT);return np.where(call,c,c-F+K)
def iv(p,F,K,T,call):                                                       # core.iv_newton with a time per row
    p,F,K,T,call=np.broadcast_arrays(p,F,K,T,call);intr=np.where(call,np.maximum(F-K,0),np.maximum(K-F,0));ok=np.isfinite(p)&(p>intr+1e-6)&(p<np.where(call,F,K))
    sq=np.sqrt(T);s=np.clip(np.sqrt(2*math.pi/T)*np.where(ok,p,1.)/F,.02,2.5)
    with np.errstate(all='ignore'):
        for _ in range(12):
            d1=(np.log(F/K)+.5*s*s*T)/(s*sq);c=F*ndtr(d1)-K*ndtr(d1-s*sq);m=np.where(call,c,c-F+K);s=np.clip(s-(m-p)/np.maximum(F*np.exp(-.5*d1*d1)/2.5066282746*sq,1e-8),.01,3)
        e=np.abs(b76(F,K,T,s,call)-p)
    return np.where(ok&(e<np.maximum(1e-3*np.where(ok,p,1),.02)),s,np.nan)
class St:pass
def fresh():
    s=St();s.iv_beta,s.iv_beta_n,s.iv_drift,s.iv_res=-4e-5,0,0.,2e-5;s.atm_hist=deque(maxlen=400);return s
def load(d,ref='lab'):
    z=np.load(f'{X}/{d}.npz');K=z['K'].astype(float);Q=z['Q'].astype(np.float64)/20;Q[Q==0]=np.nan;exp=str(z['exp']);F=z['F'].astype(float);S=z['S'].astype(float)
    mid=Q.mean(3);y,m,dd=map(int,d.split('-'));t0=datetime(y,m,dd,9,15,tzinfo=config.IST).timestamp();t=t0+5*np.arange(N)
    both=np.isfinite(mid).all(2);F0=F;F=np.where(np.isfinite(S),S,F) if ref=='engine' else F;dist=np.where(both,np.abs(K[None]-F[:,None]),np.inf);o=np.argsort(dist,1,kind='stable')[:,:2];r=np.arange(N)[:,None]
    g=np.isfinite(np.take_along_axis(dist,o,1));par=K[o]+mid[r,o,0]-mid[r,o,1];Fs=np.where(g.any(1),np.where(g,par,0).sum(1)/np.maximum(g.sum(1),1),F)
    Fs=np.where(np.abs(Fs-F)>150,F,Fs);F=F0;e=datetime.fromisoformat(exp).replace(hour=15,minute=30,tzinfo=config.IST).timestamp()
    T=np.maximum(e-t,600. if d==exp else 60.)/SPY;return K,Q,mid,exp,F,S,Fs,T,t
def day_(d,lab):
    K,Q,mid,exp,F,S,Fs,T,t=load(d);n=len(K);R=np.arange(N)[:,None]
    near=np.sort(np.argsort(np.where(np.isfinite(Fs)[:,None],np.abs(K[None]-Fs[:,None]),0),1,kind='stable')[:,:6],1);Kn=K[near];cs=Kn>=Fs[:,None]   # six strikes round the forward
    otm=iv(np.where(cs,mid[R,near,0],mid[R,near,1]),Fs[:,None],Kn,T[:,None],cs)
    beta,drift=np.full(N,np.nan),np.full(N,np.nan);lab.atm_hist.clear();lab.iv_drift=0.
    for i in range(N):                                                    # the Lab's own learning code, every 5 seconds
        if np.isfinite(Fs[i]):
            ok=np.isfinite(otm[i])
            if ok.sum()>=2:Lab._iv_learn(lab,t[i],float(Fs[i]),float(np.interp(Fs[i],Kn[i][ok],otm[i][ok])),float(F[i]),None,None)
        beta[i],drift[i]=lab.iv_beta,lab.iv_drift
    rng=np.random.default_rng([SEED,int(d.replace('-',''))]);I=60+12*np.arange(345)+rng.integers(12,size=345);rows=[];cr=np.array([True,False])
    own=iv(mid[I],Fs[I,None,None],K[None,:,None],T[I,None,None],cr[None,None]);J=[]
    for m,i in enumerate(I):
        now=datetime.fromtimestamp(t[i],config.IST);band=band_for(d,exp,now)
        if band is None or not np.isfinite(Fs[i]):continue
        g=greeks.greeks(Fs[i],np.r_[K,K],T[i],np.r_[own[m,:,0],own[m,:,1]],np.r_[np.ones(n,bool),np.zeros(n,bool)]);kts=CK.k_ts(now,exp,T[i])[0]
        for rr in (0,1):
            c=rr*n;j=pick(g['delta'][c:c+n],mid[i,:,rr],np.zeros(n),band)
            if j is None or not np.isfinite(own[m,j,rr]):continue
            bb,aa=Q[i,j,rr]
            if not aa-bb<=.05*mid[i,j,rr]:continue
            J.append((i,j,rr));rows.append([m,i,rr,K[j],d==exp,mid[i,j,rr],bb,aa,S[i],F[i],Fs[i],T[i],kts,own[m,j,rr],np.nan,*[float(g[q][c+j]) for q in ('delta','gamma','theta_min','vega')],beta[i],drift[i]])
    A=np.array(rows,float);i,j,rr=np.array(J).T;call=rr==0
    cs=K[j]>=Fs[i];A[:,14]=iv(np.where(cs,mid[i,j,0],mid[i,j,1]),Fs[i],K[j],T[i],cs);L=[]
    for h in HS:
        u=i+h;b1,a1=Q[u,j,rr].T;m1=(a1+b1)/2;good=a1-b1<=.05*m1
        L+=[np.where(good,v,np.nan) for v in (m1,b1,a1,S[u],F[u],Fs[u],iv(m1,Fs[u],K[j],T[u],call))]
    return np.c_[A,np.array(L).T]
COL=['m','i','rr','K','exp','mid','bid','ask','S','F','Fs','T','k','iv','ivo','delta','gamma','theta','vega','beta','drift']+[f'{c}{h}' for h in (5,10,15,20) for c in ('mid','bid','ask','S','F','Fs','iv')]
if __name__=='__main__':
    days=sorted(os.path.basename(p)[:10] for p in glob.glob(X+'/*.npz'));P='state.pkl';done=pickle.load(open(P,'rb')) if os.path.exists(P) else dict(lab=None,days=[],R={},b={})
    lab=fresh()
    if done['lab']:lab.__dict__.update(done['lab'])
    t0=time.time()
    for d in days:
        if d in done['days']:continue
        if time.time()-t0>30:print('more');break
        done['b'][d]=(lab.iv_beta,getattr(lab,'_b_sxx',None),getattr(lab,'_b_sxy',None));r=day_(d,lab);done['R'][d]=r;done['days'].append(d);print(d,len(r),'beta',f'{lab.iv_beta:.2e}',round(time.time()-t0,1),flush=True)
    else:print('ALL DONE')
    done['lab']={k:v for k,v in lab.__dict__.items() if k!='atm_hist'};done['col']=COL;pickle.dump(done,open(P,'wb'))
