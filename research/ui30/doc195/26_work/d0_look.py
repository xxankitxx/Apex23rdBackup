import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np
z=np.load('D:/ApexOptions/research/books25dec/px/2026-12-14.npz',allow_pickle=False)
k=[str(x) for x in z['keys']]; print(len(k),k[:3],k[-3:],z['a'].shape,z['a'].dtype,int(z['base']))
import collections; print(collections.Counter((x.split('|')[2],x.split('|')[4]) for x in k if x.count('|')==4)); print(sorted({int(float(x.split('|')[3])) for x in k if x.count('|')==4}))
