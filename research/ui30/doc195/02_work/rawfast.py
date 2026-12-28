"""Packets of one contract in a short window of one raw tape, unpacking in blocks and reading only the blocks near the time. Read only.
args: file key day HH:MM:SS.fff before after"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import zlib,json,re,sys,calendar,time
fn,key,day,hms,bef,aft=sys.argv[1:7]; y,m,d=map(int,day.split('-')); h,mi,s=hms.split(':'); T=calendar.timegm((y,m,d,int(h),int(mi),0))-19800+float(s); t0=time.time()
lo,hi=T-float(bef),T+float(aft); rt=re.compile(rb'"t":(\d{19})'); z=zlib.decompressobj(31); tail=b''; tok=None; done=False; n=0
with open('data/ticks/'+fn,'rb') as fh:
    while not done:
        c=fh.read(1<<20)
        if not c: break
        try: raw=z.decompress(c)
        except zlib.error as e: print('tape ends:',e); break
        n+=len(raw); buf=tail+raw; cut=buf.rfind(b'\n')+1; tail=buf[cut:]; buf=buf[:cut]
        p=0
        while True:                                   # the instrument list, may be renewed during the day
            a=buf.find(b'{"k":"reg"',p)
            if a<0: break
            b=buf.find(b'\n',a); 
            for it in json.loads(buf[a:b])['d']:
                if it.get('key')==key: tok=b'"'+str(it['token']).encode()+b'"'
            p=b
        g=rt.search(buf); 
        if not g: continue
        g2=rt.search(buf,max(0,len(buf)-3000)); e=int((g2 or g).group(1))/1e9
        if e<lo: continue
        if int(g.group(1))/1e9>hi: break
        for line in buf.split(b'\n'):
            if tok is None or tok not in line[:90]: continue
            r=json.loads(line); v=r['d']; t=r['t']/1e9
            if t>hi: done=True; break
            if t<lo or r.get('k')!='p' or len(v)!=23: continue
            print(f"{t-T:+7.3f}s  last {v[2]:>8}  bid {v[6]:>8} x{v[7]:<6} ask {v[8]:>8} x{v[9]:<6} day qty {v[14]} exchange {float(v[21])-T:+.1f}s")
print(f'unpacked {n/1e6:.0f} MB in {time.time()-t0:.1f} s')
