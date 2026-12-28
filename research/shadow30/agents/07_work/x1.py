from lib import *
T=Q.t30(); F=T[T.book.isin(FAM)]
def show(d,t,bk=('c20_9y','c20_9e','c20_9h','c20_9t','c20_9s')):
    for b in bk:
        x=F[(F.book==b)&(F.day==d)]; x=x[[abs(int(hm(q)[:2])*3600+int(hm(q)[3:5])*60+int(hm(q)[6:])-(int(t[:2])*3600+int(t[3:5])*60+int(t[6:])))<=6 for q in x.t_in]]
        for r in x.itertuples():
            D=B.day(d); k=D.ix[B.key(r)]; i,j=D.sec(r.t_in),D.sec(r.t_out); s=D.spot; print(d,b,hm(r.t_in),r.rr,int(r.strike),'ask %.2f bid peak %.2f sold bid %.2f at %s'%(D.ask[k,i],np.nanmax(D.bid[k,i:j+1]),D.bid[k,j],hm(r.t_out)),r.reason[8:],'cost %.1f'%r.cost,'| bid 15 min after buy: max %.2f'%np.nanmax(D.bid[k,i:i+901]),'Nifty %.0f->%.0f'%(s[i],s[j]))
for a in (('2026-12-08','10:15:05'),('2026-12-01','12:04:42'),('2026-11-17','13:04:22'),('2026-12-22','14:30:41'),('2026-12-22','09:43:28'),('2026-12-15','12:01:22'),('2026-12-07','10:25:30'),('2026-12-04','14:37:41'),('2026-12-01','12:32:30')): show(*a)
r=F[F.book=='RAW']; x=F[F.book=='c20_9x']; k=lambda z:set(zip(z.day,z.rr,z.strike,z.t_in.round(0),z.t_out.round(0))); print('RAW = c20_9x:',len(k(r)&k(x)),'of',len(r)); e=F[(F.book=='c20_9x_r002')]; print('r002 in 9x',len(k(e)&k(x)),len(e)); v=F[F.book=='c20_9x_r004']; print('r004 in 9x',len(k(v)&k(x)),len(v)); v=F[(F.book=='c20_9v')]; print('9v in 9x',len(k(v)&k(x)),len(v))
print('distinct family trades (contract, buy within 1 s)',F.assign(q=F.t_in.round(0)).drop_duplicates(['day','rr','strike','q']).shape[0],'rows',len(F))
