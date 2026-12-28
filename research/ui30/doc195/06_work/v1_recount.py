"""Second look (17:20): every number in 06.md about the books, counted again with new code from the saved per-trade measures."""
import hdr, time, numpy as np, pandas as pd
c0=time.process_time();t0=time.time()
D=pd.read_pickle('D.pkl.gz'); print('rows',len(D),'cols',len(D.columns)); print(list(D.columns))
for c in ('day','book','key'): D[c]=D[c].astype(str)
SIX={'apex_edge':'Pullback','spot_orb45':'Opening range','conductor':'Live account','noise_brk':'Breakout','ts_c20_9y':'Leader','random_entry':'Compare random'}
D['pct']=100*D.res/(D.paid_per_unit*D.qty)
print('\n-- document table: rows screened W L nogreen ge5')
for b,n in SIX.items():
    x=D[D.book==b]; s=x[x.ok.astype(bool)]; L=s[s.res<0]
    print(f'{n:15}',len(x),len(s),int((s.res>0).sum()),len(L),int((L.best_net<=0).sum()),int((L.hi.round(5)>=5).sum()),'| zero results',int((x.res==0).sum()))
print('\n-- every trade: lost of n | 5 % up & lost of 5 % up | losers never above cost | days | seen')
for b,n in SIX.items():
    x=D[D.book==b]; y=x[x.st=='seen']; up=y[y.hi.round(5)>=5]
    print(f'{n:15}',int((x.res<0).sum()),'of',len(x),'|',int((up.res<0).sum()),'of',len(up),'|',int(((y.res<0)&(y.best_net<=0)).sum()),'|',x.day.nunique(),'|',len(y))
e=D.t_out.where(D.t_out.notna(),D.hold_s); D['e']=e
print('\n-- how many different trades, by how strictly "same" is read')
defs={'document (8 fields)':['day','key','t_in','e','paid_per_unit','sold_per_unit','qty','basis'],'ignore basis':['day','key','t_in','e','paid_per_unit','sold_per_unit','qty'],'ignore units and basis':['day','key','t_in','e','paid_per_unit','sold_per_unit'],'same contract, bought and sold at the same moments':['day','key','t_in','e']}
for n,k in defs.items():
    g=D[~D.duplicated(k)]; o=g[g.ok.astype(bool)]; l=o[o.res<0]
    print(f'{n:52}',len(g),'| screened',len(o),'lost',len(l),'never',int((l.best_net<=0).sum()),'ge5',int((l.hi.round(5)>=5).sum()),'| no screen: seen',int((g.st=='seen').sum()),'lost',int(((g.st=='seen')&(g.res<0)).sum()))
# does the answer depend on which copy is kept?
k=['day','key','t_in','e']; G=D.groupby(k,sort=False).agg(n=('ok','size'),okn=('ok','sum'),lo=('res','min'),hi=('res','max'),paid=('paid_per_unit','nunique'),sold=('sold_per_unit','nunique'),q=('qty','nunique'),bas=('basis','nunique'))
print('\n-- same contract and same moments:',len(G),'| passed in every copy',int((G.okn==G.n).sum()),'in some only',int(((G.okn>0)&(G.okn<G.n)).sum()),'in none',int((G.okn==0).sum()),'| sign of result differs between copies',int(((G.lo<0)&(G.hi>=0)).sum()),'| more than one paid price',int((G.paid>1).sum()),'more than one sold price',int((G.sold>1).sum()),'units',int((G.q>1).sum()),'basis',int((G.bas>1).sum()))
o=G[G.okn>0]; print('   passes in at least one copy',len(o),'lost in every copy',int((o.hi<0).sum()),'lost in at least one',int((o.lo<0).sum()))
print(f'cpu {time.process_time()-c0:.0f}s wall {time.time()-t0:.0f}s')
