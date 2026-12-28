import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,time
t0=time.time(); lo,hi=1797998628.0,1797999388.0; n=0; tr=0; first=None; keys=None; secs=set(); val=[]
for line in open('data/evidence/2026-12-23.jsonl','rb'):
    try: at=float(line[6:line.index(b',')])
    except Exception: continue
    if at<lo: continue
    if at>hi: break
    n+=1; r=json.loads(line); t=r.get('trade')
    if t:
        tr+=1; secs.add(int(at))
        if first is None: first=(at-lo,json.dumps(t)[:600])
        val.append((at-lo,t))
print('observer rows while the 09:33 trade was held',n,'with the trade on them',tr,'distinct seconds',len(secs),'of',int(hi-lo)); print('first',first); print('last',val[-1][0] if val else None, json.dumps(val[-1][1])[:300] if val else None); print(round(time.time()-t0,1),'s')
