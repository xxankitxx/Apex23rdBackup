"""The eight sales of 23 and 24 December: the ledger's money, and every 'net if sold now' the observer recorded while the trade was open."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,pickle
R='D:/ApexOptions/data/';out={}
for d in ('2026-12-23','2026-12-24'):
    P=json.load(open(R+f'paper/{d}.json',encoding='utf8'));B=P.get('books',P)
    acc=[k for k in B if 'conductor' in k];print(d,acc)
    for k in acc:
        t=B[k].get('trades') if isinstance(B[k],dict) else None
        if t:print('  ',k,len(t),sum(bool(x.get('true_fill')) for x in t),round(sum(x.get('net_rs') or 0 for x in t),2))
    T=B['conductor']['trades']
    rows=[]
    with open(R+f'evidence/{d}.jsonl',encoding='utf8') as f:
        for line in f:
            if '"trade":[' not in line:continue
            r=json.loads(line);h=r.get('heldExit') or {}
            rows.append((r['at'],r['received'],r['trade'],h.get('contract'),h.get('units'),h.get('paperEntry'),h.get('bidSweep'),h.get('netRs'),h.get('quoteAt'),h.get('depthAt')))
    out[d]=(T,rows);print(d,len(T),'trades',len(rows),'held rows')
pickle.dump(out,open('sales.pkl','wb'))
t=out['2026-12-24'][0][0];print({k:v for k,v in t.items() if not isinstance(v,(dict,list))})
