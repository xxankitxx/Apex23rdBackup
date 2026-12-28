"""What kinds of record does a tape hold? First few MB only. Read only."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import gzip,json,collections,sys,time
p=sys.argv[1]; n=int(sys.argv[2]); c=collections.Counter(); ex={}; t0=time.time()
with gzip.open(p,'rb') as fh:
    for i,line in enumerate(fh):
        if i>=n: break
        r=json.loads(line); k=r.get('k'); d=r.get('d'); L=len(d) if isinstance(d,(list,dict)) else -1; c[(k,type(d).__name__,L if k!='reg' else 0)]+=1
        if (k,type(d).__name__,L) not in ex and k!='reg': ex[(k,type(d).__name__,L)]=line[:700]
for k,v in c.most_common(12): print(k,v)
for k,v in list(ex.items())[:6]: print(k,v.decode('utf-8','replace')[:700]); print()
print(round(time.time()-t0,1),'s')
