"""The flagged purchases that do not equal the archive's second before: what was the last price on the raw tape at the exact instant? args: day tape-file [HH:MM of the latest wanted]"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import zlib,json,re,sys,time,pandas as pd
W='research/ui30/doc195/02_work/'; day,fn=sys.argv[1:3]; t0=time.time(); A=pd.read_pickle(W+'acct2.pkl')
F=A[(A.day==day)&A.f_price&~A.same_m1&~(A.trade_age_in.astype(float)>600)].sort_values('t_in'); ev=[(float(r.t_in),r.key,float(r.entry),r.time_in) for r in F.itertuples()]; keys={e[1] for e in ev}
rt=re.compile(rb'"t":(\d{19})'); z=zlib.decompressobj(31); tail=b''; tok={}; rx=None; got=[[] for _ in ev]; n=0; stop=False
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
                if it.get('key') in keys and it.get('token'): tok[str(it['token'])]=it['key']
            rx=re.compile(rb'"d":\["(?:'+b'|'.join(re.escape(x.encode()) for x in tok)+rb')"'); p=b
        g=rt.search(buf)
        if not g: continue
        lo=int(g.group(1))/1e9; g2=None
        for g2 in rt.finditer(buf,max(0,len(buf)-6000)): pass
        hi=int((g2 or g).group(1))/1e9
        if lo>ev[-1][0]+3: break
        if rx is None or not any(e[0]-8<=hi and e[0]+3>=lo for e in ev): continue
        for m in rx.finditer(buf):
            a=buf.rfind(b'\n',0,m.start())+1; r=json.loads(buf[a:buf.find(b'\n',m.end())]); v=r['d']; t=r['t']/1e9
            if len(v)!=23: continue
            for i,e in enumerate(ev):
                if tok[v[0]]==e[1] and e[0]-8<=t<=e[0]+3: got[i].append((t,float(v[2]),float(v[6]),float(v[8])))
for e,g in zip(ev,got):
    g.sort(); b=[x for x in g if x[0]<=e[0]]; print(day,e[3],e[1],'written',e[2],'| last price on the tape at that instant',b[-1][1] if b else None,'(arrived',round(e[0]-b[-1][0],2) if b else None,'s before) | next packets:',[(round(x[0]-e[0],2),x[1]) for x in g if x[0]>e[0]][:3],'| before:',[(round(x[0]-e[0],2),x[1]) for x in b[-4:]])
print('unpacked',round(n/1e6),'MB in',round(time.time()-t0,1),'s')
