"""Quote packets AND five-level order-book frames within 6 s of every order-book-priced purchase and sale of one day (all books and accounts).
Read only on the tape; unpacks block by block and parses only the blocks near a trade. args: day tape-file out-suffix"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import zlib,json,re,sys,time,bisect,pickle,numpy as np,pandas as pd
W='research/ui30/doc195/02_work/'; day,fn,suf=sys.argv[1:4]; t0=time.time(); PAD=6.0
L=pd.read_pickle(W+'all.pkl.gz'); L=L[(L.day==day)&(L.true_fill.astype(str)=='True')]
ev=sorted({(float(t),k) for t,k in zip(L.t_in,L.key)}|{(float(t),k) for t,k in zip(L.t_out,L.key)}); T=[e[0] for e in ev]; keys={k for _,k in ev}
print(day,'rows',len(L),'moments',len(ev),'contracts',len(keys),flush=True)
def near(lo,hi):                                                  # does any moment +-PAD touch lo..hi ?
    i=bisect.bisect_left(T,lo-PAD); return i<len(T) and T[i]<=hi+PAD
def fl(x):
    try: return float(x)
    except Exception: return float('nan')
rt=re.compile(rb'"t":(\d{19})'); z=zlib.decompressobj(31); tail=b''; tok={}; rx=None; out=[]; n=0; last=T[-1]+PAD; stop=False
with open('data/ticks/'+fn,'rb') as fh:
    while not stop:
        c=fh.read(1<<20)
        if not c: break
        try: raw=z.decompress(c)
        except zlib.error as e: print('tape ends:',e); break
        n+=len(raw); buf=tail+raw; cut=buf.rfind(b'\n')+1; tail=buf[cut:]; buf=buf[:cut]; p=0
        while True:
            a=buf.find(b'{"k":"reg"',p)
            if a<0: break
            b=buf.find(b'\n',a)
            for it in json.loads(buf[a:b])['d']:
                if it.get('key') in keys and it.get('token'): tok[str(it['token']).split('!',1)[1]]=it['key']
            rx=re.compile(rb'"d":\["4\.([12])!('+b'|'.join(re.escape(x.encode()) for x in tok)+rb')"'); p=b
        g=rt.search(buf)
        if not g: continue
        g2=None
        for g2 in rt.finditer(buf,max(0,len(buf)-6000)): pass
        lo=int(g.group(1))/1e9; hi=int((g2 or g).group(1))/1e9
        if lo>last: break
        if rx is None or not near(lo,hi): continue
        for m in rx.finditer(buf):
            a=buf.rfind(b'\n',0,m.start())+1; b=buf.find(b'\n',m.end())
            r=json.loads(buf[a:b]); t=r['t']/1e9; v=r['d']; k=tok[m.group(2).decode()]
            i=bisect.bisect_left(T,t-PAD); hit=False
            while i<len(T) and T[i]<=t+PAD:
                if ev[i][1]==k: hit=True; break
                i+=1
            if not hit: continue
            if m.group(1)==b'1' and len(v)==23: out.append((k,t,'q',fl(v[2]),fl(v[6]),fl(v[7]),fl(v[8]),fl(v[9]),fl(v[14]),fl(v[21])))
            elif m.group(1)==b'2': out.append((k,t,'d',v[1],[[fl(x[0]),fl(x[1]),fl(x[4]),fl(x[5])] for x in v[2][:5] if isinstance(x,(list,tuple)) and len(x)>=8]))
pickle.dump(out,open(W+f'frames_{day}{suf}.pkl','wb')); print('kept',len(out),'packets, frames',sum(x[2]=='d' for x in out),'| unpacked',round(n/1e6),'MB in',round(time.time()-t0,1),'s')
