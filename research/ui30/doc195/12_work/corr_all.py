import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,numpy as np,pandas as pd
from corr24 import one
days=sorted(os.path.basename(f)[2:-5] for f in glob.glob('eight/n_*.json'))
rng=np.random.default_rng(12); R=pd.DataFrame([one('n_'+d,rng=rng) for d in days],index=days); R.to_csv('corr_days.csv')
pd.set_option('display.width',250); print(R.round(2).to_string())
i=rng.integers(0,len(R),(5000,len(R)))
for c in R:
    v=R[c].values; print(f"{c:12s} mean {v.mean():6.3f}  range of days drawn again {np.percentile(v[i].mean(1),2.5):6.3f} to {np.percentile(v[i].mean(1),97.5):6.3f}   lowest day {v.min():6.3f} highest {v.max():6.3f}")
