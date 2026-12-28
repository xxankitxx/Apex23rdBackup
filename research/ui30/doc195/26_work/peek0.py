import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,glob,time
t=time.time()
d=json.load(open('D:/ApexOptions/data/paper/2026-12-24.json'))
print(type(d),len(d)); print(list(d)[:12])
for k in ('apex_edge','spot_orb45','conductor','conductor_pair','pair'):
    if k in d:
        b=d[k]; print(k,{x:(b[x] if not isinstance(b[x],(list,dict)) else (type(b[x]).__name__,len(b[x]))) for x in b})
        if b['trades']:
            print(json.dumps(b['trades'][0],default=str)[:6000])
print(time.time()-t)
