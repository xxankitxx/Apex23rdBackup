import pandas as pd,numpy as np
pd.set_option('display.width',260); pd.set_option('display.max_columns',60); pd.set_option('display.max_rows',400)
F=pd.read_pickle('D:/ApexOptions/research/loss30/agents/10_work/ev.pkl'); C=['futures_only','random_entry']
A=F[~F.book.isin(C)]; pr=['m1.5_s0.4','m2.0_s0.5_novol','gap3_s0.4','gap5_s0.4']
# one row per distinct purchase (day, contract, second bought), normal exits first
A=A.assign(o=A.book.map({b:i for i,b in enumerate(['m2.0_s0.5_novol','m1.5_s0.4','m2.0_s0.5'])}).fillna(9)).sort_values(['day','t_in','o'])
A['sec']=A.t_in.round(); U=A.drop_duplicates(['day','rr','strike','sec']); U=U.copy()
nb=A.groupby(['day','rr','strike','sec']).book.nunique(); print('distinct purchases',U.groupby('period').size().to_dict())
D=A.drop_duplicates('trade'); 
for p in('last30','early16'):
    x=D[D.period==p]; print(p,'distinct trades',len(x),'lost',(x.cost<=0).sum(),x.how.value_counts().to_dict(),'days',x.day.nunique()); y=U[U.period==p]; print('   purchases',len(y),y.how.value_counts().to_dict(),round(y.cost.mean(),2))
U['id']=range(len(U)); U['tm']=pd.to_datetime(U.t_in+19800,unit='s').dt.strftime('%H:%M:%S'); U['S']=U.T_S.fillna(U.I_S); U['tr']=U.T_trend30.fillna(U.I_trend30)
c=['day','tm','book','rr','strike','dte','ask','cost','how','peak_bid','t_peak','hold_min','reason','dear_n','prem60','slip_pct','f15','fw15','o15','over15','f60','over60','iv60','back','lat','mfe','mae','fend','S','tr','brk30','run']
G=U[U.period=='last30'][c].copy(); G['reason']=G.reason.str[:9]; G['book']=G.book.str[-9:]; print(G.sort_values('cost').round(1).to_string())
U.to_pickle('D:/ApexOptions/research/loss30/agents/10_work/U.pkl')
fo=F[F.book=='futures_only']; ra=F[F.book=='random_entry']
def t(x,cols):
    return x.groupby('how')[cols].median().round(2).assign(n=x.groupby('how').size(),cost=x.groupby('how').cost.mean().round(2))
cc=['f15','o15','over15','over60','iv60','prem60','back','lat','slip_pct','af10','af30','af60','ab10','ab60','mfe','mae','t_peak','hold_min','brk30','run','tr' ]
for n,x in(('episode',U),('futures_only',fo.assign(tr=fo.T_trend30.fillna(fo.I_trend30))),('random',ra.assign(tr=0.))): print(n); print(t(x,cc).to_string())
