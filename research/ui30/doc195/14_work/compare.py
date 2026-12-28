"""Row by row: my events against the document's file 195E."""
from lib import *
import collections
e=pd.read_csv(H+'events_base.csv')
D=pd.read_csv('D:/ApexOptions/docs/195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv',encoding='utf-8-sig')
print('document rows',len(D),D.outcome.value_counts().to_dict()); r=D[D.outcome.isin(['held','broke'])]
print(r.groupby('side').outcome.value_counts().unstack().to_dict('index'),'through at contact',int((r.resolution_s==0).sum()))
print('days',D.session.nunique(),'starts present',len(D.drop_duplicates(['session','key','level_epoch'])))
e['t4']=e.t_in.round(4); D['t4']=D.level_epoch.round(4)
m=e.merge(D,left_on=['day','key','t4','side'],right_on=['session','key','t4','side'],how='outer',suffixes=('','_d'),indicator=True)
print(m._merge.value_counts().to_dict())
b=m[m._merge=='both']; print('same level',int((b.level.round(2)==b.level_d.round(2)).sum()),'same width',int((abs(b.w-b.width)<1e-4).sum()),'same dist',int((abs(b.x0-b.distance_w)<1e-4).sum()))
print('same outcome',int((b.outcome==b.outcome_d).sum()),'of',len(b)); print(pd.crosstab(b.outcome,b.outcome_d))
b=b.assign(dc=b.contact_s-b.contact_s_d,dr=b.res_s-b.resolution_s)
z=b[b.outcome.isin(['held','broke'])&b.outcome_d.isin(['held','broke'])]
print('contact second same',int((z.dc==0).sum()),'different',int((z.dc!=0).sum()),'resolution same',int((z.dr==0).sum()),'later in document',int((z.dr<0).sum()),'earlier',int((z.dr>0).sum()))
L=m[m._merge=='left_only']; print('only mine',len(L),'exactly 1.5 away',int((abs(L.x0-1.5)<1e-6).sum())); print(L[abs(L.x0-1.5)>1e-6][['day','key','t_in','side','x0','outcome']].head(12))
R=m[m._merge=='right_only']; print('only document',len(R)); print(R[['session','key','t4','side','distance_w','outcome_d']].head())
