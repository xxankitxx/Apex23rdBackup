import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pickle,numpy as np
from collections import Counter
tot=0
for day in ('2026-12-23','2026-12-24'):
    R=pickle.load(open(f'sr_{day}.pkl','rb')); tot+=len(R)
    H=[r for r in R if r[3] and not r[7]]; Fl=[r for r in R if not r[3] and not r[7]]
    print('\n',day,'rows',len(R),'held unpaused',len(H),'flat unpaused',len(Fl),'paused',sum(r[7] for r in R), 'builds',Counter(r[12] for r in R))
    for name,G in (('held',H),('flat',Fl)):
        q=np.array([r[8][4][0] or 0 for r in G],float); p=np.array([r[8][4][2] or 0 for r in G],float); a=np.abs(p)
        on=q>0
        print(name,'quality>0',on.sum(),'|pts|>=1',(a>=1).sum(),'>=3',(a>=3).sum(),'max',a.max().round(3),
          '| when present: median',np.median(a[on]).round(4),'p90',np.percentile(a[on],90).round(3),'p99',np.percentile(a[on],99).round(3),
          '| covered of 15: p10/50/90/99/max',np.percentile(15*q[on],[10,50,90,99,100]).round(2))
        V=[r for r in G if r[10] is not None and r[10].get('fut') is not None]
        print('   breakdowns',sum(r[10] is not None for r in G),'with futures price',len(V),
          'sup',sum(r[10].get('sup_level') is not None for r in V),'res',sum(r[10].get('res_level') is not None for r in V),
          'both',sum(r[10].get('balance') is not None for r in V),'b30',sum(r[10].get('balance_30s') is not None for r in V),'b5m',sum(r[10].get('balance_5m') is not None for r in V),
          'watch<30',sum((r[10].get('watch_s') or 0)<30 for r in V),'nearest obstacle candidate',sum(r[10].get('room_status')=='candidate' for r in V))
print('total rows',tot)
