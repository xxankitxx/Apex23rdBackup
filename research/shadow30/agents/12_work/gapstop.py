"""book stops are in points of the monthly future; the option follows Nifty. How far apart were they at the sale?"""
from lib import *
R=pd.read_csv(W+'data/real.csv'); R=R[R.book.isin(BK)&R.day.isin(Q.L30)]; P=[]
for d,g in R.groupby('day'):
    L=lab(d); s=pd.Series(B.day(d).spot).ffill().values; o=B.day(d).base-L.T        # B second 0 = 09:00
    for r in g.itertuples():
        a,b=int(r.i),int(r.io); 
        if b<END: P.append((d,r.book,r.dte,r.dir*(L.f[b]-L.f[a]),r.dir*(s[b-o]-s[a-o]),r.cost,r.reason,a,b,r.strike))
P=pd.DataFrame(P,columns='day book dte fut spot cost reason i io strike'.split()); P.to_csv(W+'data/gapstop.csv',index=False)
S=P[P.reason=='STOP']; print('stops',len(S),'future',S.fut.describe()[['mean','min','50%']].round(1).to_dict(),'nifty',S.spot.describe()[['mean','min','50%']].round(1).to_dict()); print(S.groupby(S.dte==0)[['fut','spot','cost']].mean().round(2)); T=P[P.reason=='TARGET']; print(T.groupby(T.dte==0)[['fut','spot','cost']].mean().round(2))
print('stops where nifty went 10+ further than the future',(S.spot<S.fut-10).sum(), 'targets where nifty lagged by 5+',(T.spot<T.fut-5).sum())
L=lab('2026-12-08'); s=pd.Series(B.day('2026-12-08').spot).ffill().values; o=B.day('2026-12-08').base-L.T; b,a=L.q(26000,-1)
i=14*3600+24*60+29-(9*3600+15*60)
for j in range(i,i+270,20): print(j-i,L.f[j],round(L.fwd[j],1),s[j-o],b[j],a[j])
for day,t,k,side,n in(('2026-12-07','10:04:51',25850,-1,700),('2026-12-15','12:55:55',25900,1,200),('2026-12-22','14:32:15',25450,-1,220)):
    L=lab(day); s=pd.Series(B.day(day).spot).ffill().values; o=B.day(day).base-L.T; h,m,x=map(int,t.split(':')); i=h*3600+m*60+x-33300; b,a=L.q(k,side); print(day,t)
    for j in range(i,i+n,n//10): print(j-i,L.f[j],s[j-o],b[j],a[j])
