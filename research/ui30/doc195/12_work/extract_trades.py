import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pandas as pd, numpy as np
R='D:/ApexOptions/'
c=['session','book','selected','time_in','time_out','rr','strike','expiry','key','t_in','t_out','hold_s','qty','paid_per_unit','sold_per_unit','outcome_rs','outcome_pct','reason','src','selection_source']
d=pd.read_csv(R+'docs/195B_QUOTE_PATH_AUDIT_25DEC.csv',usecols=c,encoding='utf-8-sig')
print(len(d),d.session.nunique())
k=d[(d.selected==1)|d.book.isin(['apex_edge','spot_orb45'])].copy()
k['end']=k.t_out.fillna(k.t_in+k.hold_s)
k['who']=np.where(k.selected==1,'account',k.book)
print(k.groupby(['who']).size())
k.to_csv('trades.csv',index=False)
# different trades
k['id']=k.session+'|'+k.key+'|'+k.t_in.round(1).astype(str)+'|'+k.end.round(1).astype(str)
print('rows',len(k),'different',k.id.nunique())
for w,g in k.groupby('who'): print(w,len(g),g.id.nunique(),g.session.min(),g.session.max(),g.session.nunique())
b=d[d.book.isin(['apex_edge','spot_orb45'])]
print(b.groupby('book').agg(n=('session','size'),days=('session','nunique'),a=('session','min'),z=('session','max')))
