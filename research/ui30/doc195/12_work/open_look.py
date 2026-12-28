# How the counts of "outside" depend on the reading of the strike, and the numbers a reader needs in plain form
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pandas as pd,numpy as np
d=pd.read_csv('out_all.csv'); f=d.fwd_out_s
print('trades outside at least 5 s:',(f>=5).sum(),'at least 60 s:',(f>=60).sum(),'median time outside when it happened',f[f>0].median(),'days with one',d[f>0].day.nunique())
print('deep: trades',(d.fwd_deep_s>0).sum(),'of which ended with a gain after charges',((d.fwd_deep_s>0)&(d.res>0)).sum(),'loss',((d.fwd_deep_s>0)&(d.res<=0)).sum())
print('otm: trades',(d.fwd_otm_s>0).sum(),'gain',((d.fwd_otm_s>0)&(d.res>0)).sum(),d[d.fwd_otm_s>0][['day','who','rr','strike','fwd_otm_s','pct']].to_string())
w=d[d.res>0]; print('winners outside',(w.fwd_out_s>0).sum(),'of',len(w),'; losers',(d[d.res<=0].fwd_out_s>0).sum(),'of',(d.res<=0).sum())
for lo,hi in ((-100,0),(0,5),(5,10),(10,20),(20,500)):
    q=d[(d.pct>lo)&(d.pct<=hi)]; print(f'result {lo} to {hi} %: trades {len(q)}, ever outside {(q.fwd_out_s>0).sum()} = {100*(q.fwd_out_s>0).mean():.0f}%, share of the time {100*q.fwd_out_s.sum()/q.held_s.sum():.1f}%')
print('entry position (strikes in the money) forward',d.fwd_in.value_counts(normalize=True).sort_index().round(3).to_dict())
print('opposite option ever outside',(d.fwd_opp_out_s>0).sum(),'share of time',round(100*d.fwd_opp_out_s.sum()/d.held_s.sum(),1))
L=d.who.str.contains('apex_edge|spot_orb45'); print('live books: opposite',(d[L].fwd_opp_out_s>0).sum(),'of',L.sum(),round(100*d[L].fwd_opp_out_s.sum()/d[L].held_s.sum(),1))
print('at the purchase: opposite already outside',(d.fwd_in>=2).sum(),'of',len(d),'; live books',((d.fwd_in>=2)&L).sum(),'of',L.sum())
