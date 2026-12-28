import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',400)
F=L.facts(); B="t28_d46 t28_gap t28_dur20 t28_core t28_all t28_nohigh t28_req t28_cheap t28_cheapK".split()
G=F[F.book.isin(B)].copy(); G['kind']=np.where(G.ep_type.str.contains('FILL'),'filler',np.where(G.dte==0,'expiry',np.where(G.ep_type.str.contains('PULL'),'pullback','other')))
G['why0']=G.reason.str.extract(r'^([A-Z_]+)')[0]
print(pd.crosstab([G.period,G.book],G.kind).to_string())
print(G.trade.nunique(), G.groupby('period').trade.nunique())
D=G.drop_duplicates('trade').copy(); D['nb']=D.trade.map(G.groupby('trade').book.nunique())
def c(x): return pd.Series(dict(n=len(x),days=x.day.nunique(),lost=(x.cost<=0).sum(),straight=(x.how=='STRAIGHT').sum(),avg=x.cost.mean(),costs_only=x.costs_only.sum(),hold=x.hold_min.median(),winavg=x.cost[x.cost>0].mean(),lossavg=x.cost[x.cost<=0].mean()))
print('distinct by kind'); print(D.groupby(['period','kind']).apply(c).round(2).to_string())
print(D.groupby(['kind','how']).apply(lambda x:pd.Series(dict(n=len(x),avg=x.cost.mean(),sum=x.cost.sum(),hold=x.hold_min.median(),t_peak=x.t_peak.median(),after10=x.after10.median(),prem60=x.prem60.mean(),prem300=x.prem300.mean(),pos10=x.pos10.mean(),slip=x.slip_pct.mean(),spread=x.spread_pct.mean(),iv=x.iv_rise.mean(),dip60=x.dip60.mean(),nifty60=(x.nifty60*np.where(x.rr=="CE",1,-1)).mean()))).round(2).to_string())
print('exit reasons'); print(D.groupby(['kind','why0']).apply(c).round(2).to_string())
ms=['prem30','prem60','prem120','prem300','vs_avg10','pos10','slip_pct','spread_pct','over_mid_pct','iv_rise','tape_gap_pct','fill_delay']
for k in ('pullback','expiry','filler'):
  x=D[D.kind==k]; print('DEARNESS fifths',k,len(x)); 
  for m in ms:
    v=x[m].dropna(); 
    if v.nunique()<5: continue
    q=pd.qcut(x[m].rank(method='first'),5,labels=False); print(m.ljust(13),' '.join(f"{x[m][q==i].mean():7.2f}:{x.cost[q==i].mean():6.2f}({(x.cost[q==i]>0).mean()*100:3.0f}%)" for i in range(5)))
D.to_pickle('D:/ApexOptions/research/loss30/agents/05_work/D.pkl'); G.to_pickle('D:/ApexOptions/research/loss30/agents/05_work/G.pkl')
