"""Packets around the moments where the corrected chart restarts on 23 December and the present repair does not."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import gzip,json,time,sys
T=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))+('%.2f'%(t%1))[1:]
ex=[json.loads(l) for l in gzip.open('data/fut_23.jsonl.gz','rt')]
op=1797996600+900
def show(hms,back=14,fwd=2):
    h,m,s=hms.split(':'); t0=op-9*3600-900+int(h)*3600+int(m)*60+float(s)
    print('---',hms); held=None
    for r in ex:
        t,ltp,q,ltt=r[1],float(r[2]),float(r[5]),float(r[6]); ok=held is None or not ltt<held-2
        new=ok and ltt!=held
        if ok: held=ltt
        if t0-back<=t<=t0+fwd: print('  ',T(t),'stamp',T(ltt)[:8],'price',ltp,'qty',f'{q:.0f}','age at arrival %.1f'%(t-ltt),'NEW' if new else '','' if ok else 'REFUSED')
        if t>t0+fwd: break
for x in sys.argv[1:]: show(x)
