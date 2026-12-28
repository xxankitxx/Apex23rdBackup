import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import sqlite3,time,numpy as np,collections,pickle
t0=time.time(); con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
rows=con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts>='2024-10-25' order by ts").fetchall(); print(len(rows),round(time.time()-t0,1))
D=collections.defaultdict(dict)
for ts,*v in rows:
    m=int(ts[11:13])*60+int(ts[14:16])-555
    if 0<=m<375: D[ts[:10]][m]=v
j={d:abs(b[365][0]-b[364][3]) for d,b in D.items() if 365 in b and 364 in b}; mon=collections.defaultdict(list)
for d,v in j.items(): mon[d[:7]].append(v)
for m,v in sorted(mon.items()): print(m,len(v),'middle jump at 15:20 %.1f, largest %.1f'%(np.median(v),max(v)))
pickle.dump(dict(D),open('spotbars.pkl','wb')); print(len(D),'days'); print('days with under 300 minutes',[d for d,b in D.items() if len(b)<300])
