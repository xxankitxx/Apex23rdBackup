# Does the document's own table carry the lowest offer in 30, 60 and 120 s, any size and full size, and do its numbers equal mine?
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np, pandas as pd
W='D:/ApexOptions/research/ui30/doc195/05_work/'
c=pd.read_csv('D:/ApexOptions/docs/195G_ACCOUNT_FILLS_25DEC.csv'); a=pd.read_pickle(W+'acct.pkl.gz')
print('rows',len(c),'mine',len(a)); print([k for k in c.columns if 'ask' in k or k in ('session','day','t_in','key','qty','paid','paid_per_unit')]); print([k for k in a.columns if k.startswith('low')])
k='session' if 'session' in c else 'day'; c['_t']=c.t_in.round(1); a['_t']=a.t_in.round(1)
m=a.merge(c[[k,'key','_t']+[q for q in c.columns if q.startswith('min_')]],left_on=['session','key','_t'],right_on=[k,'key','_t'],how='inner',suffixes=('','_doc')); print('joined',len(m),'screened',int(m.ok.sum()))
for h in (30,60,120):
    for mine,doc in ((f'lows{h}',f'min_size_ask_{h}'),(f'low{h}',f'min_ask_{h}')):
        if mine in m and doc in m:
            for nm,z in (('all',m),('screened',m[m.ok])):
                x,y=z[mine],z[doc]; both=x.notna()&y.notna(); print(h,doc,nm,'both',int(both.sum()),'differ by over a paisa',int(((x-y).abs()>.011)[both].sum()),'only one has it',int((x.notna()!=y.notna()).sum()))
