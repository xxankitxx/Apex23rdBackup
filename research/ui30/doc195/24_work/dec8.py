# 8 December, 25900 call bought 10:09:01: was the opening range wrong? Reads one ledger, one price table. Writes nothing.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes
_k=ctypes.windll.kernel32; _k.GetCurrentProcess.restype=ctypes.c_void_p; _k.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
_k.SetPriorityClass(_k.GetCurrentProcess(),0x4000)
import json,time,sys
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
t0=time.time(); day="2026-12-08"
d=json.load(open(f"data/paper/{day}.json",encoding="utf-8"))
print("ledger keys",list(d)[:12],round(time.time()-t0,1),"s")
def hms(t): return time.strftime("%H:%M:%S",time.gmtime(t+19800))
books=d.get("books") or d
for b in ("spot_orb45","conductor"):
    x=books.get(b) if isinstance(books,dict) else None
    if x is None: print(b,"not found"); continue
    tr=x.get("closed") or x.get("trades") or []
    print(b,type(x).__name__,len(tr),"closed")
    for r in tr:
        s=json.dumps(r)[:900]
        if "25900" in s: print("  ",s)
