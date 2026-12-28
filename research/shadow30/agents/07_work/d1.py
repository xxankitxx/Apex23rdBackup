from lib import *
T=Q.t30(); E=Q.early(); F=T[T.book.isin(FAM)]; FE=E[E.book.isin(FAM)]
print(Q.L30,Q.E16)
print('expiry days',sorted(T[T.dte==0].day.unique()), 'early',sorted(E[E.dte==0].day.unique()))
for b in FAM:
    x=F[F.book==b]
    for nm,z in(('all',x),('exp',x[x.dte==0]),('norm',x[x.dte>0]),('early',FE[FE.book==b])):
        c=Q.card(z); 
        if c['trades']: print(b,nm,'first',z.day.min(),c,'before costs avg',round(z.ret.mean(),2),'d>=21Nov avg',round(z[z.day>='2026-11-21'].cost.mean(),2))
p=pd.DataFrame({b:Q.daily(F[F.book==b]) for b in FAM}).reindex(Q.L30).round(1); p['exp']=[d in set(T[T.dte==0].day) for d in p.index]; print(p.to_string())
print(pd.DataFrame({b:F[F.book==b].groupby('day').size() for b in FAM}).reindex(Q.L30).fillna(0).astype(int).to_string())
