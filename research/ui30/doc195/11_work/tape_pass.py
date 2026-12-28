# One pass over one raw tape file: OI polls, the future's exchange average price (every 2 s) and its five-deep book (every second).
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import zlib,time,json,gzip,sys,re
src,out,limit=sys.argv[1],sys.argv[2],float(sys.argv[3]); t0=time.time()
T=re.compile(rb'"t":(\d{19})')
d=zlib.decompressobj(31); carry=b''; n=[0,0,0]; lastq=lastd=0; stop=False
g=gzip.open(out,'wt',compresslevel=5)
def each(chunk,tok,step,last):
    """whole lines that hold tok, no more often than every `step` seconds"""
    i=chunk.find(tok)
    while i>=0:
        a=chunk.rfind(b'\n',0,i)+1; e=chunk.find(b'\n',i); e=len(chunk) if e<0 else e
        m=T.search(chunk,a,a+60); t=int(m.group(1))/1e9 if m else 0
        if t-last>=step:
            try: r=json.loads(chunk[a:e]); yield t,r; last=t
            except Exception: pass
        i=chunk.find(tok,e)
with open('D:/ApexOptions/data/ticks/'+src,'rb') as f:
    while True:
        b=f.read(1<<20)
        if not b: break
        try: x=d.decompress(b)
        except zlib.error as err: print('zlib',err); break
        while d.eof and d.unused_data:
            u=d.unused_data; d=zlib.decompressobj(31); x+=d.decompress(u)
        x=carry+x; k=x.rfind(b'\n')
        if k<0: carry=x; continue
        chunk,carry=x[:k+1],x[k+1:]
        for t,r in each(chunk,b'"k":"chain"',0,-1):
            p=r['d']
            if isinstance(p,dict) and p.get('oi'):
                g.write(json.dumps(['c',round(t,3),p.get('expiry'),{k:[v.get('call'),v.get('put')] for k,v in p['oi'].items()}],separators=(',',':'))+'\n'); n[0]+=1
        for t,r in each(chunk,b'["4.1!58875"',2,lastq):
            q=r['d']; lastq=t
            if len(q)==23: g.write(json.dumps(['a',round(t,3),q[11],q[14]],separators=(',',':'))+'\n'); n[1]+=1
        for t,r in each(chunk,b'["4.2!58875"',1,lastd):
            q=r['d']; lastd=t
            g.write(json.dumps(['d',round(t,3),q[1],[[w[0],w[1],w[4],w[5]] for w in q[2]]],separators=(',',':'))+'\n'); n[2]+=1
        if time.time()-t0>limit: stop=True; break
g.close(); print(src,'chain polls',n[0],'averages',n[1],'books',n[2],'STOPPED EARLY' if stop else 'whole file',round(time.time()-t0,1),'s')
