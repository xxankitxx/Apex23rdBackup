import json,numpy as np,pandas as pd; pd.set_option('display.width',200,'display.max_columns',30)
d=pd.read_pickle('r3.pkl'); d['adl']=d.dl.abs(); e=d.explode('books'); 
x=e[(e.day>='2026-11-09')&(e.adl<.52)]; print('after 7 Nov, below .52 at fill, by book'); print(x.groupby('books').agg(n=('adl','size'),days=('day','nunique'),lo=('adl','min'),med=('adl','median'),first=('day','min'),last=('day','max')).sort_values('n').tail(20))
# at the trigger
x=e[(e.day>='2026-11-09')&(e.d0<.515)]; print('at the signal'); print(x.groupby('books').agg(n=('d0','size'),lo=('d0','min')).sort_values('n').tail(12))
b='t28_core_fill'; y=e[(e.books==b)]; print(y.groupby(['exp','dte']).agg(n=('adl','size'),dl=('adl','median'),r0=('r0','mean'),r1=('r1','mean'),r2=('r2','mean'))); 
for b in('t28_core_fill','t28_d46','t28_all','t28_d46_fill','premium_momentum'):
    y=e[(e.books==b)&(e.adl<.52)]; print(b,'below .52:',len(y),y.day.nunique(),'same trades 0/+1/+2 deeper',y[['r0','r1','r2']].mean().round(2).tolist(),'lost',[(y[c]<=0).sum() for c in('r0','r1','r2')])
# thin
print('thin: extra a second later'); d['thin']=d.askq<d.qty; d['ratio']=d.qty/d.askq
print(d.groupby(pd.cut(d.ratio,[0,.5,1,2,4,1e9])).agg(n=('r0','size'),r0=('r0','mean'),spr=('spr','mean')))
print('exit size', (d.bidq_out<d.qty).mean())
print(d[d.books.map(lambda b:'apex_edge' in b)].groupby('thin').agg(n=('r0','size'),r0=('r0','mean'),lost=('r0',lambda s:(s<=0).sum())))
print('rich quintiles'); 
for nm,q in(('expiry',d[d.exp]),('other',d[~d.exp])):
    c=pd.qcut(q.rich0,5); print(nm,q.groupby(c).agg(n=('r0','size'),r0=('r0','mean'),r1=('r1','mean'),rm=('r-1','mean')).round(2))
for b in('apex_edge','spot_orb45'):
    y=d[d.books.map(lambda z:b in z)].copy(); y['chg']=y['r-1']-y.r0; print(b); print(y.sort_values('chg')[['day','time','K','rr','a0','d0','d-1','r-1','r0','r1','n0','chg','rich0','reason']].iloc[list(range(6))+list(range(-8,0))].round(2).to_string()); print('d-1 >= .52 on expiry',y[y.exp]['d-1'].round(2).tolist())
