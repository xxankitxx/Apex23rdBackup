"""Every 5 seconds of a recorded day: futures middle, Nifty index, bid and ask of every near-week strike within reach. Read only on data/."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,sys,time,numpy as np
R='D:/ApexOptions/';OUT=sys.argv[1];N=4501                                     # 09:15:00 to 15:30:00 every 5 s
def day_(d):
    F=np.full(N,np.nan,np.float32);acc={};exp=None
    for p in sorted(glob.glob(R+f'data/research/ds_v2/{d}*.npz')):
        z=np.load(p);t=z['t']
        if t.ndim!=1 or not len(t):continue
        s=(t.astype(np.int64)+19800)%86400-33300;i=np.where((s>=0)&(s<=22500)&(s%5==0))[0]
        if not len(i):continue
        g=s[i]//5;fu=z['fut'][i];fa=z['fa'][i,0];m=(fu[:,0]+fu[:,1])/2;ok=(fa<=3)&(fu[:,0]>0)&(fu[:,1]>=fu[:,0]);F[g[ok]]=m[ok]
        K=z['strikes'].astype(int);n=len(K);o=z['opt'][i][:,:n];a=z['age'][i][:,:n];e=str(z['expiry']);exp=exp or e;assert e==exp,(d,e,exp)
        good=(o[...,0]>0)&(o[...,1]>=o[...,0])&(a<=15);q=np.where(good[...,None],np.rint(o*20),0).clip(0,65000).astype(np.uint16)
        for j,k in enumerate(K):
            A=acc.setdefault(int(k),np.zeros((N,2,2),np.uint16));A[g]=q[:,j]
    x=np.load(R+f'research/books25dec/px/{d}.npz');ix=list(x['keys']).index('NIFTY|SPOT');sec=900+5*np.arange(N)
    S=x['a'][ix,sec,0].astype(np.float32);S[~(x['age'][ix,sec]<=5)]=np.nan
    f=F[np.isfinite(F)];lo,hi=f.min()-200,f.max()+200;K=np.array(sorted(k for k in acc if lo<=k<=hi));Q=np.stack([acc[k] for k in K],1)
    np.savez_compressed(f'{OUT}/{d}.npz',F=F,S=S,K=K,Q=Q,exp=exp);return len(K),np.isfinite(F).mean(),np.isfinite(S).mean(),(Q[...,0]>0).mean()
if __name__=='__main__':
    days=sorted(os.path.basename(p)[:10] for p in glob.glob(R+'research/books25dec/px/*.npz'));t0=time.time()
    for d in days:
        if os.path.exists(f'{OUT}/{d}.npz'):continue
        if time.time()-t0>45:print('more');break
        print(d,*[round(float(v),3) for v in day_(d)],round(time.time()-t0,1),flush=True)
    else:print('ALL DONE')
