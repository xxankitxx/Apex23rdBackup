import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json
R='D:/ApexOptions/data/paper/'
for d in ('2026-10-19','2026-11-09','2026-12-24'):
    j=json.loads(open(R+d+'.json','rb').read())
    print(d,type(j),len(j),list(j)[:6])
    for b in ('apex_edge','conductor','RAW','random_entry'):
        v=j.get(b)
        if isinstance(v,dict) and v.get('trades'):
            t=v['trades'][0]; print(' ',b,'book keys',sorted(k for k in v if k!='trades')[:30],'n',len(v['trades']))
            print('   ',{k:(t[k] if not isinstance(t[k],(dict,list)) else type(t[k]).__name__) for k in t}); break
