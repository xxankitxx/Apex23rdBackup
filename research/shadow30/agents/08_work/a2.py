import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, pandas as pd, numpy as np
pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',400,'display.max_colwidth',70)
T=Q.t30()
T['gross']=T.ret
T['rs']=T.reason.astype(str).str.replace(r'[\d\.\-\+%]+','#',regex=True).str[:45]
for b in ['c20_9y','thr_sis','thr_hw','fx_c20_9y','random_entry']:
    x=T[T.book==b]
    print('\n##',b)
    print(x.groupby(x.dte==0).agg(n=('cost','size'),lost=('cost',lambda v:(v<=0).sum()),cost=('cost','mean'),gross=('ret','mean'),hold=('hold_min','median'),peak=('peak_bid','median'),low=('low_bid','median'),p60=('prem60','mean'),p120=('prem120','mean'),spread=('spread_pct','mean')).round(2))
    print(x.groupby('rs').agg(n=('cost','size'),lost=('cost',lambda v:(v<=0).sum()),cost=('cost','mean'),tot=('cost','sum'),peak=('peak_bid','median'),hold=('hold_min','median')).round(2).sort_values('tot'))
x=T[T.book.isin(['thr_sis','thr_hw'])]
print(x[['day','book','rr','strike','dte','t_in','hold_min','entry','cost','peak_bid','low_bid','rs','prem60','nifty60']].assign(t_in=pd.to_datetime(x.t_in+19800,unit='s').dt.strftime('%H:%M:%S')).to_string(max_colwidth=30))
