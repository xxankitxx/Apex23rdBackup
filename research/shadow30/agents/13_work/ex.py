import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q,bench as B,numpy as np,pandas as pd,datetime as dt
pd.set_option('display.width',250); pd.set_option('display.max_colwidth',110)
A=pd.read_pickle('ALL.pkl'); A=A[A.day.isin(Q.L30)]; f=pd.read_pickle('fc.pkl'); print(f.assign(day=f.day.astype(str)).groupby('model',observed=True).day.agg(['min','max']))
hm=lambda s:f'{9+s//3600:02d}:{s%3600//60:02d}:{s%60:02d}'
print('spread+charges ladder, day counts'); 
P=A.pivot_table(index='day',columns='book',values='cost',aggfunc='size'); print('trades a day',P.median().to_dict())
def show(b,r):
    D=B.day(r.day); k=D.ix[B.key(r)]; i,j=D.sec(r.t_in),D.sec(r.t_out); s=D.spot
    print(b,r.day,hm(i),hm(j),r.strike,r.rr,'ask in',D.ask[k,i],'bid out',D.bid[k,j],'best bid',np.nanmax(D.bid[k,i:j+1]),'bid 5/15 min after buy',D.bid[k,min(i+300,B.N-1)],D.bid[k,min(i+900,B.N-1)],'nifty in/out/+5',s[i],s[j],s[i+300],'net %.2f'%r.cost,'|',r.why,'|',str(r.reason)[:80])
for b in('s03_recruit','s01_transmit','s01_ctl_cash','p02_clock','p02_top1','p05_adaptive'):
    x=A[A.book==b]; m=x.cost.median()
    for r in list(x.nsmallest(1,'cost').itertuples())+list(x.assign(z=(x.cost-m).abs()).nsmallest(2,'z').itertuples())+list(x.nlargest(1,'cost').itertuples()): show(b,r)
r=A[(A.book=='p02_top1')].nlargest(1,'strn'); show('p02_top1 highest stated',next(r.itertuples())); 
x=A[(A.book=='p02_top1')&(A.cost<0)].nlargest(3,'strn'); [show('top1 high stated, lost',q) for q in x.itertuples()]
x=A[(A.book=='s03_recruit')&(A.day=='2026-12-23')]; print('s03 on 23 Dec',len(x),x.cost.sum(),(x.cost+.52).sum()); 
# points: what s03 pays per day
print(A[A.book=='s03_recruit'].groupby('day').cost.agg(['size','sum']).assign(costs=lambda v:v['size']*.52).describe().loc[['mean','50%']])
c=set(zip(A[A.book=='s01_transmit'].day,A[A.book=='s01_transmit'].t_in.round(-1),A[A.book=='s01_transmit'].side)); 
for a,b in(('p02_top1','p02_clock'),('p05_adaptive','p02_clock'),('s01_ctl_sfut','s01_ctl_cash'),('s01_transmit','s01_ctl_cash'),('s03_recruit','s01_transmit')):
    u,v=A[A.book==a],A[A.book==b]; n=0
    for q in u.itertuples(): w=v[(v.day==q.day)&(v.side==q.side)&((v.t_in-q.t_in).abs()<=3)]; n+=len(w)>0
    print(a,'buys within 3 s of',b,round(n/len(u),2))
