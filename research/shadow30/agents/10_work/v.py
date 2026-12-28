from com import *
M=pd.read_pickle(W+'M.pkl'); R=pd.read_pickle(W+'raw.pkl')
b=['m2.0_s0.4','m2.0_s0.5','m2.0_s0.6']; x=M[M.book.isin(b)]
print(x[x.day.isin(['2026-11-13','2026-12-03'])][['day','book']]); print(M[(M.day=='2026-12-24')&~M.book.isin([FO,'random_entry'])].t_out.max(), M[(M.day.isin(['2026-11-13','2026-12-03']))&~M.book.isin([FO,'random_entry'])].groupby(['day','book']).size())
q=M[M.book.isin([FO,NV,S4])]; m=q.T_trend30.isna()&q.I_trend30.isna(); print('no recorded trend',m.groupby([q.per,q.book]).sum()); 
z=M[M.book==S5]; d=[]
for r in z.itertuples():
    rec=r.T_trend30 if pd.notna(r.T_trend30) else r.I_trend30; D=day(r.day); d.append((rec,D['tr30'][int(r.t_in-D['t_open'])]*r.d))
d=pd.DataFrame(d).dropna(); print(len(d),(d[0]-d[1]).abs().describe())
k=M[(M.book==FO)&(M.trd>=20)&(M.per=='L30')]; k2=k[k.day!='2026-12-08']; print(len(k2),k2.cost.mean(),k2.cost.sum()); f=k[~k.day.isin(['2026-12-08'])]
