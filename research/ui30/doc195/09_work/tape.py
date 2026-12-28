# One tape file -> the Nifty future's and the index's quote packets, plus every silence on the whole feed over 0.8 s.
# Works on blocks of bytes, so only the wanted lines are parsed.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import zlib,sys,json,re,time,gzip
src,out=sys.argv[1:3]; t0=time.time(); LIMIT=float(sys.argv[3]) if len(sys.argv)>3 else 170
FUT=b'"4.1!58875"'; SPOT=b'"4.1!NIFTY 50"'
# recv_ns moves only on quote packets (4.1), never on depth (4.2)
QT=re.compile(rb'"t":(\d{19}),"d":\["4\.1!')
d=zlib.decompressobj(31); carry=b''; n=nf=ns=0; last=None; sil=[]; other=[]
g=gzip.open(out,'wt',compresslevel=4)
def lines(chunk):
    global nf,ns
    for tok,name in ((FUT,'f'),(SPOT,'s')):
        i=chunk.find(tok)
        while i>=0:
            a=chunk.rfind(b'\n',0,i)+1; b=chunk.find(b'\n',i); b=len(chunk) if b<0 else b
            try: r=json.loads(chunk[a:b])
            except Exception: i=chunk.find(tok,b); continue
            q=r.get('d')
            if r.get('k')=='p' and isinstance(q,list) and isinstance(q[0],str):
                if name=='f' and len(q)==23:
                    g.write(json.dumps(['f',r['t'],q[2],q[3],q[4],q[14],q[21],q[22],q[6],q[8]],separators=(',',':'))+'\n'); nf+=1
                elif name=='s' and len(q)==21:
                    g.write(json.dumps(['s',r['t'],q[2],q[19]],separators=(',',':'))+'\n'); ns+=1
            i=chunk.find(tok,b)
stopped=False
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
        n+=chunk.count(b'\n'); lines(chunk)
        for m in QT.findall(chunk):
            t=int(m)
            if last is not None and t-last>800_000_000: sil.append([last/1e9,t/1e9])
            if last is None or t>last: last=t
        for tok in (b'"k":"reg"',b'"k":"meta"',b'"k":"ev',b'"k":"feed',b'"k":"state'):
            i=chunk.find(tok)
            while i>=0:
                other.append(chunk[max(0,i-1):i+120].decode('utf8','replace')); i=chunk.find(tok,i+20)
        if time.time()-t0>LIMIT: stopped=True; break
g.write(json.dumps(['silence',sil])+'\n'); g.write(json.dumps(['other',other[:40]])+'\n'); g.close()
print(src[-26:],'lines',n,'future',nf,'index',ns,'silences over 0.8 s',len(sil),'over 3 s',sum(b-a>3 for a,b in sil),'stopped early' if stopped else 'whole file',round(time.time()-t0,1),'s')
