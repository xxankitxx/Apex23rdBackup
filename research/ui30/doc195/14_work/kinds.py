"""Names, ages and 'known at that moment' of the levels in the 11,749 observations. No outcomes."""
from lib import *
v=pd.read_csv(H+'visits_1.csv'); v['early']=v.sec<1800
L=v.label.fillna('')
print('observations',len(v),'with more than one name',int(L.str.contains(r'\+').sum()))
print(L.value_counts().to_string())
OR=L.str.contains('OR '); SW=L.str.contains('swing'); PR=L.str.contains('prior'); DY=L.str.contains('day ')
print('\nstarts before 09:30: observations',int(v.early.sum()),'| OR name before 09:30',int((OR&v.early).sum()),'of all OR',int(OR.sum()),'| only the OR name, before 09:30',int((L.isin(['OR high','OR low'])&v.early).sum()))
print('by outcome state OR early', v[OR&v.early].state.value_counts().to_dict())
s=v[SW]; print('swings',len(s),'known at purchase',int((s.piv_known==1).sum()),'pattern complete only later',int((s.piv_known==0).sum()),'no such pivot in one-second prices',int(s.piv_known.isna().sum()))
print('contacts among swings',s[s.state=='contact'].piv_known.value_counts(dropna=False).to_dict())
print('age of swing bar end at purchase, s',s.piv_age.describe(percentiles=[.01,.05,.25,.5,.75,.95]).round(0).to_dict())
print('swing age under 120 s',int((s.piv_age<120).sum()))
d=v[DY]; print('day extreme',len(d),'age known',int(d.ext_age.notna().sum()),d.ext_age.describe(percentiles=[.05,.1,.25,.5,.75]).round(0).to_dict(),'younger than 60 s',int((d.ext_age<60).sum()),'younger than 300 s',int((d.ext_age<300).sum()))
print(d[d.piv_known==0].head())
x=s[s.piv_known!=1]; print(x[['day','key','t_in','sec','side','label','level','piv_known','piv_age','state']].head(25).to_string())
