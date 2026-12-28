"""Step 8: the two live books, whole record: which exit sold, where it landed after spread and charges, and what happened to
gains that stopped short of the book's own protection. Reads pair.csv. Cost basis: offer paid, bid received, both charges, 780 units."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import pandas as pd,numpy as np
H='D:/ApexOptions/research/ui30/doc195/04_work/'
d=pd.read_csv(H+'pair.csv')
Q=780
def fee(q,v,buy,day):
    sl=-(-int(q)//(3510 if day<'2026-11-02' else 1755)); return 1.18*(20*sl+v*.0003563)+v*(.00003 if buy else .0015)
def net(day,paid,out): return 100*((out-paid)*Q-fee(Q,paid*Q,True,day)-fee(Q,out*Q,False,day))/(paid*Q)
d['paid']=np.where(d.entry_ask>0,d.entry_ask,d.entry); d['sold']=np.where(d.exit_bid>0,d.exit_bid,d.exit)
d['after']=[net(r.session,r.paid,r.sold) for r in d.itertuples()]
d['best']=100*np.maximum(d.peak_pts.fillna(0),d.best_prem.fillna(0)-d.entry)/d.entry
d['why']=d.reason.str.extract(r'^([A-Z\-]+)')[0]
for b,g in d.groupby('book'):
    print('\n==',b,'trades',len(g),'days',g.session.nunique(),g.session.min(),'to',g.session.max(),'| won after costs',(g.after>0).sum(),'lost',(g.after<=0).sum())
    print(g.groupby('why').agg(n=('after','size'),lost=('after',lambda x:(x<=0).sum()),low=('after','min'),mid=('after','median'),high=('after','max'),best_mid=('best','median')).round(1).to_string())
    top=20 if b=='apex_edge' else 18
    for lo,hi in ((5,10),(10,15),(15,top),(10,top),(5,top)):
        x=g[(g.best>=lo)&(g.best<hi)]; print(f'   best price +{lo} to +{hi} %: {len(x)} trades, {(x.after<=0).sum()} ended at a loss, average result {x.after.mean():.1f} %, sum {x.after.sum():.0f}')
    x=g[g.best>=top]; print(f'   best price +{top} % or more: {len(x)} trades, {(x.after<=0).sum()} lost, average {x.after.mean():.1f} %')
    x=g[g.best<5]; print(f'   best price under +5 %: {len(x)} trades, {(x.after<=0).sum()} lost, average {x.after.mean():.1f} %')
r=d[(d.session>='2026-12-23')]; print(r[['session','book','time_in','time_out','key','entry','paid','best','sold','after','reason']].round(2).to_string())
print(d[(d.book=='apex_edge')].groupby(d.session.str[:7]).reason.apply(lambda s:s.str.extract(r'^([A-Z\-]+)')[0].value_counts().to_dict()).to_string())
print(d[d.why.isin(['LOCK','TARGET'])&(d.after<=0)][['session','book','time_in','reason','after']].to_string())
print('Pullback sales by a lock (older rules):',d[(d.book=='apex_edge')&(d.why=='LOCK')].session.tolist())
print('target sales of Pullback: landing after costs',d[(d.book=='apex_edge')&(d.why=='TARGET')].after.describe(percentiles=[.05,.5,.95]).round(2).to_dict())
