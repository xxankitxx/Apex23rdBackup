import pandas as pd,numpy as np; pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',200)
F=pd.read_pickle('D:/ApexOptions/research/loss30/agents/01_work/real.pkl'); L=F[F.period=='last30']
print(L.groupby(['book','ep_type']).cost.agg(['size',lambda v:(v<=0).sum(),'mean','sum']).round(2))
print(L.pivot_table(index='book',columns='how',values='cost',aggfunc=['size','sum']).round(0))
U=L.sort_values('book').drop_duplicates('trade'); print('distinct',len(U), 'purchases',len(L.drop_duplicates(['day','rr','strike','minute'])))
U=L.assign(b=L.t_in.round()).drop_duplicates(['day','rr','strike','b'])
fe=['R','f','imp','pul','ratio','eff','dayext','leg','fall60','fall300','sig','turn','dear_lvl','off_top','stop_ratio','prem60','prem300','vs_avg10','pos10','slip_pct','spread_pct','iv_rise','dip60','dip120','t_peak','low_bid','minute','delta','fill_delay']
for nm,x in (('live book apex_edge',L[(L.book=='apex_edge')]),('all distinct purchases',U)):
  for ep in ('SPOT-PULLBACK','SPOT-RETEST'):
    y=x[x.ep_type==ep]; print(nm,ep,len(y)); y=y.assign(dayext=y.dayext.astype(float)); print(y.groupby('how')[fe].median().round(2).T); print(y.groupby('how').size().to_dict())
A=L[L.book=='apex_edge']; print(A.groupby('how').cost.agg(['size','sum','mean'])); print('dear',A.groupby('dear').cost.agg(['size',lambda v:(v<=0).sum(),'mean']))
for c in ['prem60','vs_avg10','slip_pct','spread_pct','iv_rise','over_mid_pct']: 
  q=pd.qcut(U[c],5,duplicates='drop'); print(U.groupby(q).cost.agg(['size',lambda v:(v<=0).sum(),'mean']).round(2))
col=['day','book','t','strike','rr','entry','cost','how','peak_bid','t_peak','low_bid','hold_min','R','f','imp','pul','ratio','eff','dayext','leg','fall60','fall300','turn','dear_lvl','prem60','vs_avg10','slip_pct','iv_rise','dip60','dip120','ep_type','reason']
U=U.assign(t=pd.to_datetime(U.t_in+19800,unit='s').dt.strftime('%H:%M:%S'))
bks=L.assign(b=L.t_in.round()).groupby(['day','rr','strike','b']).book.agg(lambda v:'+'.join(sorted(v)))
def pr(x): 
  for r in x[col].round(2).to_dict('records'): print({k:v for k,v in r.items() if v==v})
print('STRAIGHT worst'); pr(U[U.how=='STRAIGHT'].nsmallest(16,'cost'))
print('DEAR lost'); pr(U[U.dear&(U.cost<=0)].nsmallest(12,'cost'))
print('BACK'); pr(U[U.how=='UP_10'].nsmallest(8,'cost'))
