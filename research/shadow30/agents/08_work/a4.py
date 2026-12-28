import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, pandas as pd, numpy as np
pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',400)
T=Q.t30(); T['hm']=pd.to_datetime(T.t_in+19800,unit='s').dt.strftime('%H:%M:%S'); T['ho']=pd.to_datetime(T.t_out+19800,unit='s').dt.strftime('%H:%M:%S')
y=T[T.book=='c20_9y']; f=T[T.book=='fx_c20_9y']; s=T[T.book=='st15_c20_9y']; ts=T[T.book=='ts_c20_9y']; tp=T[T.book=='tp_c20_9y']
c=['day','book','rr','strike','hm','ho','entry','cost','peak_bid','reason']
print(y[y.day=='2026-12-22'][c].to_string())
for d,k in(('2026-12-11',25650),('2026-12-08',25950),('2026-11-17',25450)):
    print(T[(T.day==d)&(T.strike==k)&T.book.isin(['c20_9y','fx_c20_9y','st15_c20_9y','tp_c20_9y','pgb_c20_9y'])][c].to_string())
g=f[f.day=='2026-12-08'].sort_values('t_in')[c]; print(g.to_string())
def tape(d,k,s,e,ce,x=None):
    pass
for d,rr,k in(('2026-12-11','CE',25650),('2026-12-08','CE',25950)):
    D=B.day(d)
    for r in T[(T.day==d)&(T.strike==k)&(T.rr==rr)&T.book.isin(['c20_9y','st15_c20_9y','tp_c20_9y'])].itertuples():
        q=D.ix[B.key(r)]; i,j=D.sec(r.t_in),D.sec(r.t_out); print('TAPE',d,r.book,r.hm,'ask',D.ask[q,i],'sold bid',D.bid[q,j],'best bid',np.nanmax(D.bid[q,i:j+1]),'nifty',D.spot[i],D.spot[j])
for b in ['c20_9y','ts_c20_9y','fx_c20_9y']:
    x=T[T.book==b]
    for n,m in(('before 21 Nov',x.day<'2026-11-21'),('since',x.day>='2026-11-21')): print(b,n,Q.card(x[m]))
# fx on ordinary days vs the parent, whole days
a=y[y.dte!=0]; b=f[f.dte!=0]; print('fx ordinary days',Q.judge(a,b)); a=y[y.dte==0]; b=f[f.dte==0]; print('fx expiry',Q.judge(a,b))
from collections import Counter
E=y[y.dte==0]; print('expiry sec to SL',E[E.reason.str.contains('SL')].hold_min.describe()); print('never +3',(E.peak_bid<3).sum())
