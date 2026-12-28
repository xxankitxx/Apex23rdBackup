import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pickle,json,numpy as np
from collections import Counter
for day in ('2026-12-23','2026-12-24'):
    R=pickle.load(open(f'sr_{day}.pkl','rb'))
    S=[(r[0],r[10].get('sigma15')) for r in R if r[10] is not None]
    x=np.array([a[1] if a[1] is not None else np.nan for a in S],float)
    w=np.where(np.isfinite(x),np.clip(x/2,1.5,6),3)
    print(day,'votes',len(S),'sigma missing',np.isnan(x).sum(),'sigma15 p5/25/50/75/95',np.nanpercentile(x,[5,25,50,75,95]).round(2),'width p5/50/95',np.percentile(w,[5,50,95]).round(2),'share at floor 1.5',(w<=1.5).mean().round(3))
    keys=Counter(k for r in R if r[10] is not None for k in r[10]); print(dict(keys))
    json.dump([[a[0],a[1]] for a in S],open(f'sigma_{day}.json','w'))
    print([ (r[0],r[10]) for r in R if r[10] and r[10].get('sup_level')][:2])
