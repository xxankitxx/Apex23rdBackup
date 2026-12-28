"""Gap between the options' forward and the index at each start, and its average over the 5, 10 and 30 minutes before (only the past is used)."""
import sys,time
from x2_sample import *
P=pickle.load(open('state.pkl','rb'));o={};t0=time.time()
for d in P['days']:
    z=np.load(f'{X}/{d}.npz');K=z['K'].astype(float);Q=z['Q'].astype(np.float64)/20;Q[Q==0]=np.nan;F=z['F'].astype(float);S=z['S'].astype(float);mid=Q.mean(3)
    both=np.isfinite(mid).all(2);dist=np.where(both,np.abs(K[None]-F[:,None]),np.inf);a=np.argsort(dist,1,kind='stable')[:,:2];r=np.arange(N)[:,None];g=np.isfinite(np.take_along_axis(dist,a,1));par=K[a]+mid[r,a,0]-mid[r,a,1];Fs=np.where(g.any(1),np.where(g,par,0).sum(1)/np.maximum(g.sum(1),1),F);Fs=np.where(np.abs(Fs-F)>150,F,Fs)
    gap=Fs-S;ok=np.isfinite(gap);c=np.r_[0,np.cumsum(np.where(ok,gap,0))];n=np.r_[0,np.cumsum(ok)];i=P['R'][d][:,1].astype(int);v=[gap[i]]
    for w in (60,120,360):
        lo=np.maximum(i-w,24);v.append((c[i+1]-c[lo])/np.maximum(n[i+1]-n[lo],1))                    # from 09:17 on, the present included
    o[d]=np.array(v).T
pickle.dump(o,open('gap.pkl','wb'));print(len(o),round(time.time()-t0,1))
