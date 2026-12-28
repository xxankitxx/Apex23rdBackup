import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pandas as pd,numpy as np
for dd in ('23','24'):
    d=pd.read_csv(f'ev_held_{dd}.csv',encoding='cp1252'); u=d[(d.halted==0)&d.pts.notna()]
    fut=u.scope.astype(str).str.contains('Fut tested')
    print(dd,'held rows with a level answer',len(u),'| points: mean |p| %.2f, median %.2f, 95%% %.2f, largest %.2f'%(u.pts.abs().mean(),u.pts.abs().median(),u.pts.abs().quantile(.95),u.pts.abs().max()),
          '| covered share mean %.3f'%u.covered.mean(),'| futures chart tested %.1f%% of rows'%(100*fut.mean()),'| points without futures: mean |p| %.2f'%u.pts[~fut].abs().mean(),'max %.2f'%u.pts[~fut].abs().max())
    print(u.groupby(['key','src']).agg(n=('pts','size'),mean=('pts','mean'),lo=('pts','min'),hi=('pts','max'),tested=('tested','mean'),cov=('covered','mean')).round(2).to_string())
