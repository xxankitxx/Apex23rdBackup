# Everything the futures and option charts were given on one day, besides the trades of the future: AVWAP lines (the project's own
# Anchors class on its own files, nothing saved), OI polls, the five-deep futures book, Nifty, and the last option prices.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",APEX_PORT="8911")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import sys,json,gzip,time; sys.path.insert(0,'D:/ApexOptions')
import numpy as np
from apex.dashboard_anchors import Anchors
dd=sys.argv[1]; day='2026-12-'+dd; W='D:/ApexOptions/research/ui30/doc195/11_work/data/'; t0=time.time()
A=Anchors(day,persist=False); print('sessions',A.prev,A.older,'future history',{k:v for k,v in A.futures.items()},A.methods,'earlier swings',{k:len(v) for k,v in A.earlier.items()})
out=gzip.open(W+f'full_{dd}.jsonl.gz','wt',compresslevel=5); w=lambda r:out.write(json.dumps(r,separators=(',',':'))+'\n')
files=['ctx_23.jsonl.gz'] if dd=='23' else ['ctx_24a.jsonl.gz','ctx_24b.jsonl.gz']
n={'c':0,'a':0,'d':0}; last=None; lastp=None
for f in files:
    for l in gzip.open(W+f,'rt'):
        r=json.loads(l); k=r[0]
        if k=='c':
            if r[2]!='2026-12-29': continue
            w(r); n['c']+=1
        elif k=='a':
            if r[1]<A.open or not r[2] or r[2]<=0: continue
            v=A.view(r[1],{},{},(float(r[2]),float(r[3])),'2026-12-29','2026-12-29')
            if v is None: continue
            fu=v['future']; p=[[x['kind'],x['start'],x['known'],x['line'],x['rank']] for x in fu['pivots']]; e=[[x['kind'],x['day'],x['start'],x['line'],x['rank']] for x in fu['earlier']]
            w(['a',r[1],fu['today'],fu['previous'],fu['second'],p,e]); n['a']+=1
        elif k=='d':
            b=[[x[0],int(x[1])] for x in r[3] if x[0] and x[0]>0 and x[1]>0]; s=[[x[2],int(x[3])] for x in r[3] if x[2] and x[2]>0 and x[3]>0]
            if b and s: w(['d',r[1],b,s]); n['d']+=1
out.close()
z=np.load(f'D:/ApexOptions/research/books25dec/px/{day}.npz',allow_pickle=True); keys=[str(k) for k in z['keys']]; a=z['a']; age=z['age']
px=np.nan_to_num(a[:,:,0]).astype('<f4'); ag=np.minimum(np.nan_to_num(age,nan=60000,posinf=60000),60000).astype('<u2')
open(W+f'opt_{dd}.bin','wb').write(px.tobytes()+ag.tobytes())
json.dump(dict(keys=keys,seconds=int(px.shape[1]),base=int(z['base'])),open(W+f'opt_{dd}.json','w'))
print(day,n,keys[0],'spot row',keys.index('NIFTY|SPOT'),round(time.time()-t0,1),'s')
