import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import gzip,sys,re
from collections import Counter
p=sys.argv[1]; n=0; k=Counter(); ex={}
with gzip.open(p,'rb') as f:
    for l in f:
        n+=1
        a=l[:14]; k[a[:12]]+=1
        if a[:12] not in ex: ex[a[:12]]=l[:420]
        if n>=60000: break
print(n,k.most_common(12))
for a,b in ex.items(): print(b)
