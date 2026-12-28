import sys;sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/loss30/agents/27_work']
import tools as L,numpy as np,pandas as pd,pickle
from eng import *
W='D:/ApexOptions/research/loss30/agents/27_work/'; pd.set_option('display.width',250)
T=pd.concat([pd.read_pickle(W+f'tr_tape{p}.pkl') for p in range(3)]); T['key']=T.idea+T.x.astype(str)
F=L.facts(); F=F[F.period=='last30'][['day','book','a','how','dear','peak_bid','rr','strike','cost','why']] if 'a' in F else F
import calendar,time
b0=F.day.map(lambda d: calendar.timegm(time.strptime(d,'%Y-%m-%d')))-19800+9*3600; F=F.assign(ti=(F.t_in-b0).astype(int)-900)
S=T[T.key.isin(['0own','A200','B200','C100','D200'])].pivot_table(index=['book','day','ti'],columns='key',values='rs_lot',aggfunc='first').reset_index()
M=S.merge(F[['day','book','ti','rr','strike','how','dear','peak_bid','cost','t_in','prem60','over_mid_pct','trade']],on=['day','book','ti'],how='inner').drop_duplicates('trade'); M['at']=pd.to_datetime(M.t_in+19800,unit='s').dt.strftime('%H:%M:%S')
c=['day','at','book','rr','strike','cost','peak_bid','0own','A200','B200','C100','D200']; Q=M[M.book.isin(['apex_edge','c20_9y','spot_dc12_t12','t28_fill'])]
print('STRAIGHT');print(Q[Q.how=='STRAIGHT'].nsmallest(8,'cost')[c].round(1).to_string());print('DEAR');print(Q[(Q.dear)&(Q.cost<=0)].nsmallest(8,'cost')[c+['prem60']].round(1).to_string());print('GAVE BACK');print(Q[(Q.how=='UP_10')].nsmallest(8,'cost')[c].round(1).to_string())
print('mean Rs a lot by kind of trade');print(M[M.book!='random_entry'].groupby(['book','how'])[['0own','A200','B200','C100','D200']].mean().round(0).to_string());print(M.groupby(['book','dear'])[['0own','A200','C100','D200']].mean().round(0).to_string())
for k in ['0own','A200','C100','D200']: print(k,'winners turned losers',int(((M['0own']>0)&(M[k]<=0)).sum()),'losers turned winners',int(((M['0own']<=0)&(M[k]>0)).sum()))
X=T[T.idea.isin(list('DGCF'))]; print('worst per lot');print(X.nsmallest(8,'rs_lot')[['book','idea','x','day','ti','rs_lot','pct','lots']].to_string())
