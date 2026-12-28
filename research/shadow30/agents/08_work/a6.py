import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, pandas as pd, numpy as np
T=Q.t30(); T['hm']=pd.to_datetime(T.t_in+19800,unit='s').dt.strftime('%H:%M:%S'); T['ho']=pd.to_datetime(T.t_out+19800,unit='s').dt.strftime('%H:%M:%S')
k=lambda b,e:set(zip(*[T[(T.book==b)&((T.dte==0)==e)&(T.day>='2026-11-17')][c] for c in('day','rr','strike','t_in','t_out')]))
for a,b,e in(('ts_c20_9y','tp_c20_9y',True),('ts_c20_9y','st15_c20_9y',False)): print(a,b,'only in first',len(k(a,e)-k(b,e)),'only in second',len(k(b,e)-k(a,e)),'both',len(k(a,e)&k(b,e)))
for bk,d,h in(('fx_c20_9y','2026-11-17','13:04:22'),('c20_9y','2026-11-17','13:04:22'),('fx_c20_9y','2026-11-17','13:05:16'),('fx_c20_9y','2026-12-08','14:21:06'),('fr_c20_9y','2026-12-22','13:50:42'),('c20_9y','2026-12-22','13:50:42'),('c20_9y','2026-12-22','13:46:14'),('thr_sis','2026-12-21','14:47:07'),('thr_sis','2026-12-14','12:33:09')):
    r=T[(T.book==bk)&(T.day==d)&(T.hm==h)].iloc[0]; D=B.day(d); q=D.ix[B.key(r)]; i,j=D.sec(r.t_in),D.sec(r.t_out); s=D.bid[q,i:j+1]
    print(bk,d,h,'-',r.ho,int(r.strike),r.rr,'60s before',D.ltp[q,i-60],'ask',D.ask[q,i],'best bid',np.nanmax(s),'sold bid',D.bid[q,j],'cost %.1f'%r.cost,'nifty',D.spot[i-60],D.spot[i],D.spot[j],r.reason[:40])
y=T[(T.book=='c20_9y')&(T.dte==0)]; l=y[y.hm>='13:30:00']; print('expiry from 13:30',len(l),l.cost.mean(),(l.cost<=0).sum())
d=T[T.book=='c20_9y']; print('30 days ordinary',Q.card(d[d.dte!=0]),'\nexpiry',Q.card(d[d.dte==0])); g=d[d.day=='2026-11-13']; print(g[['hm','ho','cost']]); print(T[(T.day=='2026-11-13')&(T.book=='fx_c20_9y')][['hm','ho','cost']])
print(T[T.book.isin(['thr_sis','thr_hw'])].groupby('book').cost.agg(['mean','sem']))
