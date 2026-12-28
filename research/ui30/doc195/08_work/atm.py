import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pickle,json,numpy as np
from collections import Counter
W=os.path.dirname(os.path.abspath(__file__))
for d in ('2026-12-23','2026-12-24'):
    j=json.load(open(f'{W}/px_{d}.json')); a=np.fromfile(f'{W}/px_{d}.f32','<f4').reshape(len(j['keys']),2,j['n']); sp=a[j['keys'].index('NIFTY|SPOT'),0]
    R=pickle.load(open(f'{W}/sr_{d}.pkl','rb')); c=Counter(); df=Counter(); ex=[]
    for r in R:
        if r[3] is None and not r[7] and r[10] and r[10].get('fut'):
            i=int(r[0])-j['base']
            if not 0<=i<j['n']: continue
            f=r[10]['fut']; s=float(sp[i]); c['n']+=1; c['fut']+= r[5]==round(f/50)*50; c['spot']+= r[5]==round(s/50)*50; df[r[5]-round(s/50)*50]+=1
            if len(ex)<3 or c['n']%700==0: ex.append((r[5],round(s,1),f))
    print(d,c,df,ex[:12])
