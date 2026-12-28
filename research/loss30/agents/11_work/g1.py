import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,pandas as pd
F=L.facts(); BK='straddle_spike futures_only random_entry premium_momentum fade_switch fade_switch_r002 fade20 fade60 fade60x fade3x'.split(); X=F[F.book.isin(BK)&(F.period=='last30')]; U=X.drop_duplicates('trade')
print('rows',len(X),'distinct',len(U),'lost',(U.cost<=0).sum(),U.how.value_counts().to_dict(),'sum by how',U.groupby('how').cost.agg(['mean','sum']).round(1).to_dict())
e=U[U.dte==0]; s=U[U.how=='STRAIGHT']; print('worst 20 straight on expiry:',(s.nsmallest(20,'cost').dte==0).sum(),'after 13:00',(s.nsmallest(20,'cost').minute>=225).sum(),'straight by regime',s.regime.value_counts().head(8).to_dict(),'random regimes',X[X.book=='random_entry'].regime.value_counts().head(8).to_dict())
r=[]
for b in BK:
    x=X[X.book==b]; l=x[x.cost<=0]; r.append((b,len(x),len(l),(x.how=='STRAIGHT').sum(),(l.peak_bid>=5).sum(),l.dear.sum()))
print(r)
d=X[X.book=='random_entry']; print('random without best trade: dear avg',d[d.dear].cost.sort_values().iloc[:-1].mean().round(2),'best',d.cost.nlargest(3).round(1).tolist(),'dear winners',(d[d.dear].cost>0).sum(),d.dear.sum())
Y=pd.read_csv('yardstick_every_book.csv') if 0 else pd.read_csv('D:/ApexOptions/research/loss30/agents/11_work/yardstick_every_book.csv'); q=Y[Y.period=='last30']; print(len(q),'below p.05',(q.p<.05).sum()); print(Y[Y.book.isin(['p02_top1','p02_clock','n01_ctl_flow','spot_dc12_t12_first','adv_expand','n01_absorb'])].to_string())
