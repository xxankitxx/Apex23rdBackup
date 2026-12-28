"""Step 13: what the page's own recorder held about the live account's trades on 23 and 24 Dec: the shape of the "trade" list, and any
stop, lock or floor value in the rows while a trade was held. Text filter first, one line at a time."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,sys,time
R='D:/ApexOptions/'; t0=time.time()
for day in ('2026-12-23','2026-12-24'):
    n=0; keys=set(); last=None; shapes={}
    for line in open(R+f'data/evidence/{day}.jsonl','rb'):
        if b'"trade":[' not in line: continue
        n+=1; i=line.index(b'"trade":[')+8; j=line.index(b']',i); tr=line[i:j+1]
        try: v=json.loads(tr)
        except Exception: v=['?']
        shapes[(len(v),tuple(type(x).__name__ for x in v))]=shapes.get((len(v),tuple(type(x).__name__ for x in v)),0)+1
        if v[:1]!=last: last=v[:1]; print(day,time.strftime('%H:%M:%S',time.localtime(json.loads(line)['at'])),v)
    print(day,'rows with a trade',n,shapes,round(time.time()-t0,1),'s')
