import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, numpy as np, pandas as pd
c=['day','rr','strike','expiry','t_in','t_out','entry','exit','ret','reason','peak_bid','low_bid','cost','regime']
T=pd.concat([Q.t30().assign(p='30'),Q.early().assign(p='16')])
for b in ('apex_edge','spot_orb45'):
    x=T[T.book==b]
    for p in ('30','16'): print(b,p,Q.card(x[x.p==p]))
x=T[T.book=='spot_orb45'].sort_values('t_in')
hm=lambda t,d: int(t)-B.day(d).base
f=lambda s: '%02d:%02d:%02d'%(9+s//3600,s%3600//60,s%60)
for _,r in x.iterrows():
    D=B.day(r.day); sp=D.spot; w=sp[900:3600]; print(r.day,r.p,r.rr,int(r.strike),r.expiry,f(hm(r.t_in,r.day)),f(hm(r.t_out,r.day)),r.entry,r.exit,round(r.cost,1),'OR',np.nanmin(w).round(2),np.nanmax(w).round(2),'|',str(r.why)[:75],'|',r.reason[:30])
D=B.day('2026-12-08'); print(D.base,len(D.keys),[k for k in D.keys if 'CE' in k])
