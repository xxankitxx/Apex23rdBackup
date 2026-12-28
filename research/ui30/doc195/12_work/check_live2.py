import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd
from corr24 import get
h,a=get('exact_24'); H,b=get('n_2026-12-24'); A=dict(zip(np.round(h['t0']+a[:,0]).astype(int),a)); B=dict(zip(np.round(H['t0']+b[:,0]).astype(int),b))
k=sorted(set(A)&set(B)); x=np.array([np.nansum(A[t][3:11]) for t in k]); y=np.array([np.nansum(B[t][3:11]) for t in k]); same=np.array([abs(A[t][1]-B[t][1])<1 for t in k])
print('two rebuilds of 24 Dec: lines',len(k),'same strike in the middle %.0f%%'%(100*same.mean()),'agreement of the sums %.3f'%np.corrcoef(x,y)[0,1],'when the middle strike is the same %.3f'%np.corrcoef(x[same],y[same])[0,1])
c=[np.corrcoef([np.nan_to_num(A[t][3+i]) for t in np.array(k)[same]],[np.nan_to_num(B[t][3+i]) for t in np.array(k)[same]])[0,1] for i in range(8)]; print('each chart against itself, same middle strike',np.round(c,3))
d=pd.read_csv('ev_held_24.csv',encoding='cp1252'); d=d[(d.halted==0)&d.pts.notna()]; d['s']=np.floor(d['at']).astype(int); d=d.drop_duplicates('s')
for nm,M in (('futures rounded',A),('forward rounded',B)):
    for sh in (-1,0,1,2):
        q=d[[(s+sh) in M for s in d.s]]; y=np.array([np.nansum(M[s+sh][3:11])*(1 if z.endswith('CE') else -1) for s,z in zip(q.s,q.key)]); f=q.scope.astype(str).str.contains('Fut tested').values
        print(nm,'shift',sh,'n',len(q),'agreement with the saved points, futures untested rows %.3f'%np.corrcoef(q.pts.values[~f],y[~f])[0,1])
