"""How far the laptop's clock was behind the exchange, by half hour: the smallest (arrival - trade second) of the futures packets that brought a new second."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import gzip,json,time
from collections import defaultdict
T=lambda t:time.strftime('%H:%M',time.gmtime(t+19800))
for dd in ('23','24'):
    op=(1797996600 if dd=='23' else 1798083000)+900; B=defaultdict(list); held=None
    for l in gzip.open(f'data/fut_{dd}.jsonl.gz','rt'):
        r=json.loads(l); t,ltt=r[1],float(r[6])
        if t<op or ltt<op or t>op+23400: continue
        if held is None or ltt>held: B[int((t-op)//1800)].append(t-ltt); held=ltt
    print(dd,'Dec: arrival minus trade second, smallest / 5th percentile / median by half hour')
    print('   ','  '.join(f"{T(op+1800*k)} {min(v):+.2f}/{sorted(v)[len(v)//20]:+.2f}/{sorted(v)[len(v)//2]:+.2f}" for k,v in sorted(B.items())))
