"""On which days did the future stand more than 150 points from the options' own forward (the Lab's guard then swaps in the future's price)?"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,sys,numpy as np
for f in sorted(glob.glob(sys.argv[1]+'/*.npz')):
    z=np.load(f);K=z['K'].astype(float);Q=z['Q'].astype(np.float32)/20;Q[Q==0]=np.nan;mid=Q.mean(3);F=z['F'].astype(float);S=z['S'].astype(float)
    both=np.isfinite(mid).all(2)
    def par(ref):
        d=np.where(both,np.abs(K[None]-ref[:,None]),np.inf);o=np.argsort(d,1,kind='stable')[:,:2];r=np.arange(len(ref))[:,None];g=np.isfinite(np.take_along_axis(d,o,1));p=K[o]+mid[r,o,0]-mid[r,o,1];return np.where(g.any(1),np.where(g,p,0).sum(1)/np.maximum(g.sum(1),1),np.nan)
    a=par(F);gap=F-a;bad=np.abs(gap)>150
    if np.nanmax(np.abs(gap))>100:print(os.path.basename(f)[:10],'expiry',str(z['exp']),'future minus options forward: middle %.0f, largest %.0f | share of the day over 150: %.1f %%'%(np.nanmedian(gap),np.nanmax(np.abs(gap)),100*np.nanmean(bad)))
