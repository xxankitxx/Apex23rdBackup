import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sys
P="D:/ApexOptions/data/paper/"
for d in ("2026-10-17","2026-10-18","2026-10-19","2026-11-02","2026-11-09"):
    js=json.loads(open(P+d+".json","rb").read())
    print("=====",d,type(js),len(js))
    for k,b in js.items():
        if isinstance(b,dict):
            tr=b.get("trades")
            print("  ",k,{kk:(vv if not isinstance(vv,(list,dict)) else type(vv).__name__+str(len(vv))) for kk,vv in list(b.items())[:14]})
        else: print("  ",k,str(b)[:200])
        if d=="2026-11-09" and list(js).index(k)>40: break
