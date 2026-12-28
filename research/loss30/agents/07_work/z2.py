import pandas as pd,numpy as np,sys
sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
F=pd.read_pickle('over.pkl'); F['exp']=F.expiry==F.day; T=F[F.period=='last30']; FAM='c20_8x c20_9x c20_9t c20_9v c20_9e c20_9h c20_9s c20_9y c20_9x_r002 c20_9x_r004 RAW'.split()
dy=lambda v:((1+v/100).prod()-1)*100
U=T[T.book.isin(FAM)].drop_duplicates('trade'); print('distinct',len(U),'lost',(U.cost<=0).sum(),'straight',(U.how=='STRAIGHT').sum()); V=U.sort_values('t_in').drop_duplicates(['day','rr','strike','t_in']); print('distinct buys',len(V),(V.groupby('exp').size()).to_dict())
X=L.facts(); X=X[(X.period=='last30')&X.book.isin(FAM)]; rows=[]
why={'exp':'expiry: Nifty turned within seconds of the 10-minute break; the option was already up about a quarter in two minutes','no':''}
for b in FAM:
    g=T[T.book==b]; x=X[X.book==b]; n=g[~g.exp]; r=n[n.over180>=1.36]; d0=g.groupby('day').cost.apply(dy); d1=g.drop(r.index).groupby('day').cost.apply(dy); z=(d1.reindex(L.L30).fillna(0)-d0.reindex(L.L30).fillna(0))
    s=f'{len(r)} refused, {(r.cost<=0).sum()} lost, {(r.cost>0).sum()} won, {r.cost.mean():+.1f} % each; day {z.mean():+.2f}' if len(r) else 'no other-day trades'
    print(b,s,'days',r.day.nunique(),'odd',round(z.values[::2].mean(),2),'even',round(z.values[1::2].mean(),2),'kept normal',round(n.drop(r.index).cost.mean(),2))
    v={'c20_9y':'KEEP','c20_9s':'KEEP','c20_9x':'KEEP'}.get(b,'STOP')
    rows.append((b,len(g),int((g.cost<=0).sum()),int((g.how=='STRAIGHT').sum()),int(g.how.isin(['UP_5','UP_10']).sum()&-1) if 0 else int(((g.how=='UP_5')|(g.how=='UP_10')).sum()),int((x.dear&(x.cost<=0)).sum()),'expiry days: Nifty turned within seconds of breaking its 10-minute range','the 20-point jump that is the signal has already lifted the option about 26 % in two minutes (expiry days)','volatility only: '+('IV jump (ivz, expiry); IV rich +3.5 points; OI wall' if b=='c20_9y' else 'IV jump (ivz, expiry)' if b!='c20_8x' else 'none')+'; no check of price against Nifty, none between signal and fill','count only: other-day buys 1.4 % or more over fair (idea A)',s,v))
pd.DataFrame(rows,columns='book,trades,lost,straight,gave_back,dear_lost,why_straight,why_dear,entry_check_today,best_change,effect,verdict'.split(',')).to_csv('books.csv',index=False)
y=T[T.book=='c20_9y'].sort_values('t_in'); print('c20_9y by how x exp'); e=y[y.exp]; print('expiry winners top8 sum',e.cost.nlargest(8).sum().round(0),'rest',(e.cost.sum()-e.cost.nlargest(8).sum()).round(0)); H=y[y.how!='STRAIGHT']; print('hindsight without straight losers: day',H.groupby('day').cost.apply(dy).reindex(L.L30).fillna(0).mean().round(1),'as is',y.groupby('day').cost.apply(dy).reindex(L.L30).fillna(0).mean().round(1))
xe=X[(X.book=='c20_9y')&(X.expiry==X.day)]; print('slip>=2%',xe[xe.slip_pct>=2].cost.agg(['size','mean',lambda v:(v<=0).sum()]).round(1).to_dict(),'rest',xe[~(xe.slip_pct>=2)].cost.agg(['size','mean',lambda v:(v<=0).sum()]).round(1).to_dict())
s=xe[xe.how=='STRAIGHT']; print('expiry straight: hold min',s.hold_min.describe().round(1).to_dict(),'recovered above buy within 10 min of the sale',(s.after10*(1+s.cost/100)).round(1).tolist()); w=xe[xe.cost>=30]; print('big winners prem120',w.prem120.round(0).tolist(),'low_bid',w.low_bid.round(1).tolist())
for l in (1.0,1.36,1.5,2.0):
    n=y[~y.exp]; r=n[n.over180>=l]; print('line',l,len(r),(r.cost<=0).sum(),round(r.cost.mean(),2),'kept',round(n.drop(r.index).cost.mean(),2))
A=T[(T.book=='random_entry')&~T.exp]; print('random entry over line',(A.over180>=1.36).sum(),A[A.over180>=1.36].cost.mean(),A[A.over180<1.36].cost.mean())
