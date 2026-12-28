"""Packets of one contract in one short window of one raw tape. Read only. args: day key HH:MM:SS before after [part file index]"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import gzip,json,re,sys,glob,calendar,time
day,key,hms,bef,aft=sys.argv[1:6]; part=sys.argv[6] if len(sys.argv)>6 else ''
y,m,d=map(int,day.split('-')); h,mi,s=map(int,hms.split(':')); T=calendar.timegm((y,m,d,h,mi,s))-19800; t0=time.time()
p=f'data/ticks/{day}{part}.jsonl.gz'; tok=None; n=0; first=None
lo,hi=(T-float(bef))*1e9,(T+float(aft))*1e9; rt=re.compile(rb'"t":(\d+)')
with gzip.open(p,'rb') as fh:
    for line in fh:
        n+=1
        if line.startswith(b'{"k":"reg"'):
            for it in json.loads(line)['d']:
                if it.get('key')==key: tok=str(it['token']).encode()
            continue
        if n%5000==0:
            g=rt.search(line)
            if g and int(g.group(1))>hi: break
            if time.time()-t0>85: print('stopped at',time.strftime('%H:%M:%S',time.gmtime(int(g.group(1))/1e9+19800)) if g else '?'); break
        if tok is None or tok not in line[:120]: continue
        g=rt.search(line); t=int(g.group(1))
        if t>hi: break
        if t<lo: continue
        r=json.loads(line); v=r['d']
        if r.get('k')!='p' or not isinstance(v,list) or len(v)!=23: continue
        print(f"{(t/1e9-T):+7.3f}s  last {v[2]:>8}  bid {v[6]:>8} x{v[7]:<6} ask {v[8]:>8} x{v[9]:<6} last qty {v[13] if len(v)>13 else ''} day qty {v[14]} exch time {int(float(v[21]))-T:+d}s")
print('lines',n,'sec',round(time.time()-t0,1))
