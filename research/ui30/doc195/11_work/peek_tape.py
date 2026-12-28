import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import zlib,time
d=zlib.decompressobj(31); t0=time.time(); raw=out=0; seen={}
with open('D:/ApexOptions/data/ticks/2026-12-23.jsonl.gz','rb') as f:
    f.seek(0)
    while raw<(24<<20):
        b=f.read(1<<20); raw+=len(b); x=d.decompress(b); out+=len(x)
        while d.eof and d.unused_data:
            u=d.unused_data; d=zlib.decompressobj(31); x+=d.decompress(u)
        for name,tok in (('chain',b'"k":"chain"'),('q',b'"4.1!58875"'),('dep',b'"4.2!58875"'),('dep2',b'!58875')):
            i=x.find(tok)
            if i>=0 and seen.get(name,0)<2:
                seen[name]=seen.get(name,0)+1
                a=x.rfind(b'\n',0,i)+1; e=x.find(b'\n',i); print(name,x[a:e][:700].decode('utf8','replace'))
print(raw>>20,'MB gz ->',out>>20,'MB in',round(time.time()-t0,1),'s')
