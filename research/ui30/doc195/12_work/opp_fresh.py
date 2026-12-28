# 24 Dec, held 25500 put from 09:28:57: had the 25500 call (never one of the eight) traded in the last 5 seconds, which is what the live packet asks for?
# One part of one tape, one hour, stops at 09:46 or after 50 seconds of work.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import gzip,json,time,calendar,re
base=calendar.timegm((2026,12,24,0,0,0))-19800; T=lambda h,m,s: base+h*3600+m*60+s
A,B=T(9,28,57),T(9,45,54); want=['25500|CE','25500|PE','25550|CE','25550|PE']; tok={}; rx=None; rows={w:[] for w in want}; t0=time.time(); n=0; shown=0; last=None
with gzip.open('D:/ApexOptions/data/ticks/2026-12-24.jsonl.gz','rb') as f:
    for line in f:
        n+=1
        if n%20000==0 and time.time()-t0>50: print('stopped by the clock'); break
        if line.startswith(b'{"k":"reg"'):
            r=json.loads(line); w0=[it for it in r['d'] if it.get('kind')=='opt' and it.get('week')==0]; ks=sorted({float(it['key'].split('|')[3]) for it in w0})
            print('registry: weekly options',len(w0),'strikes',len(ks),'from',ks[0] if ks else None,'to',ks[-1] if ks else None)
            tok={it['token']:'|'.join(it['key'].split('|')[3:5]) for it in w0 if '|'.join(it['key'].split('|')[3:5]) in want and it.get('token')}
            rx=re.compile(b'"d":\\["(?:'+b'|'.join(re.escape(t.encode()) for t in tok)+b')"') if tok else None; continue
        if rx is None or not rx.search(line): continue
        r=json.loads(line); v=r.get('d')
        if r.get('k')!='p' or not isinstance(v,list): continue
        t=int(r['t'])/1e9; last=t
        if t>B: break
        if t<A-30: continue
        if shown<2: print('example row',len(v),str(v)[:420]); shown+=1
        rows[tok[v[0]]].append((t,v))
print('read',n,'lines in %.0f s, last time'%(time.time()-t0),time.strftime('%H:%M:%S',time.gmtime(last+19800)) if last else None)
json.dump({k:[(t,v) for t,v in x] for k,x in rows.items()},open('opp_rows.json','w'))
print({k:len(x) for k,x in rows.items()})
