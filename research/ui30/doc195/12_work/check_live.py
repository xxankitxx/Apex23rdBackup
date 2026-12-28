# Does the rebuild give the points that were really saved live? Held rows of the two days against the rebuilt 15-second lines (a put turns the sign).
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd,json
from corr24 import get,one
for dd in ('23','24'):
    r=one('exactR_'+dd); q=one('exact_'+dd); print(dd,'repair on ',{k:round(float(r[k]),3) for k in ('pair','eff','price','fut','fut5','absF','absS','absEach','maxS')}); print(dd,'as it ran ',{k:round(float(q[k]),3) for k in ('pair','eff','price','fut','fut5','absF','absS','absEach','maxS')})
    h,a=get('exact_'+dd); t=h['t0']+a[:,0]; tot=np.nansum(a[:,2:11],1); m=dict(zip(np.round(t).astype(int),tot))
    d=pd.read_csv(f'ev_held_{dd}.csv',encoding='cp1252'); d=d[(d.halted==0)&d.pts.notna()]; d['s']=np.floor(d['at']).astype(int); d=d.drop_duplicates('s'); d=d[d.s.isin(m)]
    x=d.pts.values; y=np.array([m[s]*(1 if k.endswith('CE') else -1) for s,k in zip(d.s,d.key)]); e=np.abs(x-y)
    print(dd,'seconds compared',len(x),'agreement (correlation) %.3f'%np.corrcoef(x,y)[0,1],'same within 0.01: %.1f%%'%(100*(e<.01).mean()),'within 0.05: %.1f%%'%(100*(e<.05).mean()),'largest gap %.2f'%e.max())
