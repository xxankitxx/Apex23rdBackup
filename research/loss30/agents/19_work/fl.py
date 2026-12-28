from c import *
F=rows('last30'); F['k']=F.reason.astype(str).str.extract(r'^(EARLY_CUSHION|BREAKEVEN|STALL_LOCK|COUNCIL BE_LOCK|COUNCIL BE$|COUNCIL STALL_LOCK|LOCK|COUNCIL HALF_LOCK|COUNCIL EXP_TRAIL|COUNCIL FWD_TRAIL)')[0]; U=F[F.k.notna()].drop_duplicates('trade')
print(U.groupby('k').agg(n=('cost','size'),days=('day','nunique'),lost=('cost',lambda v:(v<=0).sum()),avg=('cost','mean'),ret=('ret','mean'),peak=('peak_bid','mean'),next10=('after10_end','mean')).round(2))
print(F[F.k.isin(['EARLY_CUSHION','COUNCIL BE'])].groupby(['book','k']).agg(n=('cost','size'),lost=('cost',lambda v:(v<=0).sum()),avg=('cost','mean')).round(2))
A=F.drop_duplicates('trade'); print(A.how.value_counts().to_dict(),len(A)); D=F[F.book.isin(['apex_edge','spot_orb45','c20_9y'])]; print(D.groupby(['book','how']).cost.agg(['size','mean']).round(1).unstack(0))
