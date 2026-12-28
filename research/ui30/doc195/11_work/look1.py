import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,gzip,sys
from collections import Counter
# layout of agent 09's extract: 0 line no, 1 at, 2 received, 3 sequence, 4 worker, 5 gatewayBuild, 6 recovery, 7 stream, 8 halted, 9 guard, 10 trade, 11 contract, 12 detail[4], 13 structure record, 14 gaps ... 19 levels, 20 w0
for d in ('23','24'):
    n=v=0; ex=[]; lv=0; keys=Counter(); held=0
    for l in gzip.open(f'data/ev_{d}.jsonl.gz','rt'):
        r=json.loads(l); n+=1
        if r[13]: v+=1; keys.update([len(r[13])]);
        if r[19]: lv+=1
        if r[10]: held+=1
        if r[13] and r[13].get('sup_level') and r[13].get('res_level') and len(ex)<3: ex.append(r)
    print(d,'rows',n,'with breakdown',v,'with series',lv,'held',held,keys.most_common(3))
    for e in ex: print(json.dumps(e)[:1200])
