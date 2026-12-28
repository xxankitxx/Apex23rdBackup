"""Show whole quiet spells packet by packet."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import gzip,json,sys,time
T=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))+('%.2f'%(t%1))[1:]
dd=sys.argv[1]; want=int(sys.argv[2]); mn=float(sys.argv[3])
ex=[json.loads(l) for l in gzip.open(f'data/fut_{dd}.jsonl.gz','rt')]
op=(1797996600 if dd=='23' else 1798083000)+900
held=None; start=None; buf=[]; shown=0
for r in ex:
    t,ltp,q,ltt=r[1],float(r[2]),float(r[5]),float(r[6])
    if t<op+1800 or ltt<op: continue
    ok=held is None or not ltt<held-2
    if ok and ltt!=held:
        if start is not None and t-start>mn and len(buf)>2:
            print(f'--- spell {T(start)} to {T(t)} = {t-start:.1f} s')
            for b in buf[-26:]: print('   ',b)
            print('    next:',T(t),'stamp',T(ltt),'price',ltp,'qty',q,'bid/ask',r[8],r[9])
            shown+=1
            if shown>=want: break
        start=t; buf=[]
    if ok: held=ltt
    buf.append(f"{T(t)} stamp {T(ltt)[:8]} price {ltp} qty {q:.0f} bid/ask {r[8]} {r[9]} {'' if ok else 'REFUSED'}")
