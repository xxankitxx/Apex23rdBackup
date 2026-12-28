import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
X=pd.read_pickle('X.pkl'); X=X[X.period=='last30']; X['bad']=X.day.isin(['2026-11-13','2026-12-03','2026-12-24'])
pd.set_option('display.width',300); pd.set_option('display.max_colwidth',95); pd.set_option('display.max_columns',40)
D=X.sort_values('cost').drop_duplicates('trade').copy(); D['bk']=D.trade.map(X.groupby('trade').book.apply(lambda v:'+'.join(sorted(set(v)))))
# anatomy
S=D[D.how=='STRAIGHT']; W=D[D.cost>0]
for nm,q in (('STRAIGHT',S),('other lost',D[(D.cost<=0)&(D.how!='STRAIGHT')]),('WON',W)):
    print(nm,len(q),'sec to sale med',(q.hold_min*60).median(),'| Nifty at sale: against>=3',round((q.nif_exit<=-3).mean(),2),'flat',round((q.nif_exit.abs()<3).mean(),2),'with>=3',round((q.nif_exit>=3).mean(),2),'| mid at sale med',round(q.mid_exit.median(),2),'| bid first5s vs paid',round(q.bid_first5.median(),2),'| noise med',round(q.noise.median(),2),'| tick5 med',round(q.tick.median(),2),'burst med',round(q.burst.median(),2),'lean',round(q['lean'].median(),2),'chase',round(q.cap.median(),2),'nifty60 with',round((q.nifty60*q.s).median(),1))
print('straight flat-index cost sum',S[S.nif_exit.abs()<3].cost.agg(['size','sum','mean']).round(1).to_dict(),'against',S[S.nif_exit<=-3].cost.agg(['size','sum','mean']).round(1).to_dict(),'with',S[S.nif_exit>=3].cost.agg(['size','sum','mean']).round(1).to_dict())
print('straight later >=5% within 10 min after sale',round((S.after10>=5).mean(),2),' mean end',round(S.after10_end.mean(),2))
print('sale within 10 s',(S.hold_min*60<=10).sum(),'20 s',(S.hold_min*60<=20).sum(),'30',(S.hold_min*60<=30).sum(),'60',(S.hold_min*60<=60).sum())
c='day time book rr strike dte ask cost peak_bid low_bid secs nif_exit burst prem300 cap noise lean tick nifty60 dear_n after10 bad'.split()
X['time']=pd.to_datetime(X.t_in+19800,unit='s').dt.strftime('%H:%M:%S'); X['secs']=(X.hold_min*60).round()
for b in X.book.unique():
    g=X[X.book==b]; print('\n==',b)
    for nm,q in(('straight',g[g.how=='STRAIGHT'].nsmallest(5,'cost')),('dear lost',g[g.dear&(g.cost<=0)].sort_values(['dear_n','cost'],ascending=[False,True]).head(5)),('gave back',g[g.cost<=0].nlargest(5,'peak_bid'))):
        print(nm); print(q[c+['reason','why']].round(2).to_string(index=False,header=nm=='straight'))
