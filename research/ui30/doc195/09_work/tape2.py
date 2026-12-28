# Index packets only, from a given time on (the first run stopped at its one-minute limit).
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import zlib,sys,json,re,time,gzip
src,out,since,LIMIT=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); t0=time.time()
SPOT=b'"4.1!NIFTY 50"'; TM=re.compile(rb'"t":(\d{19})')
d=zlib.decompressobj(31); carry=b''; ns=0; stopped=False; g=gzip.open(out,'wt',compresslevel=4); lastt=0
with open(src,'rb') as f:
    while True:
        raw=f.read(1<<20)
        if not raw: break
        try: x=d.decompress(raw)
        except zlib.error as e: print('zlib',e); break
        while d.eof and d.unused_data:
            u=d.unused_data; d=zlib.decompressobj(31); x+=d.decompress(u)
        x=carry+x; k=x.rfind(b'\n')
        if k<0: carry=x; continue
        chunk,carry=x[:k+1],x[k+1:]
        m=TM.search(chunk,max(0,len(chunk)-4000))
        if m: lastt=int(m.group(1))/1e9
        if lastt>=since:
            i=chunk.find(SPOT)
            while i>=0:
                a=chunk.rfind(b'\n',0,i)+1; b=chunk.find(b'\n',i); b=len(chunk) if b<0 else b
                try:
                    r=json.loads(chunk[a:b]); q=r['d']
                    if r['k']=='p' and len(q)==21: g.write(json.dumps(['s',r['t'],q[2],q[19]],separators=(',',':'))+'\n'); ns+=1
                except Exception: pass
                i=chunk.find(SPOT,b)
        if time.time()-t0>LIMIT: stopped=True; break
g.close(); print('index',ns,'last time',lastt,'stopped early' if stopped else 'whole file',round(time.time()-t0,1),'s')
