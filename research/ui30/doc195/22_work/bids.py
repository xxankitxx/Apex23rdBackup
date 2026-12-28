import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,json
z=np.load('D:/ApexOptions/research/books25dec/px/2026-12-24.npz',allow_pickle=True)
keys=[str(k) for k in z['keys']];a=z['a'];age=z['age'];base=float(z['base']);out={'base':base,'from':900,'keys':{}}
for i,k in enumerate(keys):
    if k=='NIFTY|SPOT':continue
    b=a[i,900:14400,1];g=age[i,900:14400]
    out['keys']['|'.join(k.split('|')[3:])]=[round(float(x),2) if x>0 and y<=5 else None for x,y in zip(b,g)]
json.dump(out,open('bids24.json','w'));print(list(out['keys']),len(b))
