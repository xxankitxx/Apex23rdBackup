"""Recovered prices in the outage: when each open trade's own exit level was first crossed. Read-only."""
import pandas as pd,numpy as np
P='D:/ApexOptions/data/recovered/2026-12-24/ALL_gap_123328_125033.parquet'
d=pd.read_parquet(P,columns=['key','close','high','low','datetime'])
for c in('close','high','low'): d[c]=d[c].astype(float)
def s(k): return d[d.key==k].sort_values('datetime').reset_index(drop=True)
O='NIFTY|OPT|2026-12-29|'
print(d.datetime.min(),d.datetime.max())
for k in('NIFTY|SPOT','NIFTY|FUT',O+'25350|CE',O+'25400|CE',O+'25400|PE'):
    x=s(k); i,j=x.close.idxmax(),x.close.idxmin()
    print(k,len(x),'first',x.close[0],'last',x.close.iloc[-1],'max',x.close[i],x.datetime[i][11:],'min',x.close[j],x.datetime[j][11:],'low',x.low.min(),'high',x.high.max())
def cross(k,lv,up,lab,after='12:33:28'):
    x=s(k); x=x[x.datetime.str[11:]>=after]; h=x[x.close>=lv] if up else x[x.close<=lv]
    print(lab,k[-8:],lv,'>=' if up else '<=', 'NEVER' if h.empty else (h.datetime.iloc[0][11:],h.close.iloc[0],'seconds beyond',len(h)))
cross(O+'25350|CE',139.05*.9,False,'t28 family -10% stop')
cross(O+'25400|CE',113.65*.9,False,'t28_d46 family -10% stop')
cross('NIFTY|SPOT',25296.0,False,'pb45 family origin stop')
cross(O+'25400|PE',139.10*1.1,True,'t28_fill +10% target')
cross(O+'25400|PE',139.10*.93,False,'t28_fill -7% stop')
cross(O+'25400|PE',148.25*1.1,True,'spot_ft_prem10 +10% target')
cross(O+'25400|PE',148.25*.9,False,'spot_ft_prem10 -10% stop')
cross('NIFTY|FUT',25371.5-12,False,'n01 target');cross('NIFTY|FUT',25371.5+10,True,'n01 stop')
cross(O+'25400|PE',145.7*1.05,True,'p05 +5%');cross(O+'25400|PE',145.7*.95,False,'p05 -5%')
def at(k,t):
    x=s(k);x=x[x.datetime.str[11:]<=t];return x.close.iloc[-1],x.datetime.iloc[-1][11:]
print('n01 clock 12:36:37',at(O+'25400|PE','12:36:37'),'p05 clock 12:37:35',at(O+'25400|PE','12:37:35'))
print('at 12:50:32',at(O+'25350|CE','12:50:32'),at(O+'25400|CE','12:50:32'),at(O+'25400|PE','12:50:32'),at('NIFTY|SPOT','12:50:32'))
