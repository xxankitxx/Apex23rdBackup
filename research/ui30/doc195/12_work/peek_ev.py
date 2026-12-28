import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json
n=0
with open('D:/ApexOptions/data/evidence/2026-12-24.jsonl','rb') as f:
    for l in f:
        if b'"trade":[' in l:
            n+=1
            if n in (60,):
                r=json.loads(l); 
                for k,v in r.items(): print(k,':',json.dumps(v)[:1500])
                break
