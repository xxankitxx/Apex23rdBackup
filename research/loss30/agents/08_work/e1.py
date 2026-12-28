import sys;sys.path.insert(0,'D:/ApexOptions/research/loss30');import tools as L,pandas as pd,numpy as np,time
pd.set_option('display.width',260,'display.max_columns',60,'display.max_rows',500,'display.max_colwidth',40)
F=L.facts();F=F[F.period=='last30']
B='c20_9y fx_c20_9y fr_c20_9y rx_c20_9y tp_c20_9y pgb_c20_9y pm_c20_9y st15_c20_9y lw_c20_9y ts_c20_9y thr_sis thr_hw'.split()
X=F[F.book.isin(B)].copy().sort_values('t_in')
X['hm']=X.t_in.map(lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800)))
# signal id: same contract, bought within 3s
X=X.sort_values(['day','rr','strike','t_in']);X['sig']=((X.groupby(['day','rr','strike']).t_in.diff().fillna(99)>3)).cumsum()
X.to_pickle('x.pkl')
print('distinct buys',X.sig.nunique(),'distinct trades',X.trade.nunique(),'days',X.day.nunique())
Y=X[X.book=='c20_9y'];Y=Y.assign(exp=Y.dte==0)
for nm,g in Y.groupby('exp'):
  print('EXP' if nm else 'NORMAL',len(g),'lost',(g.cost<=0).sum());print(g.groupby('how').agg(n=('cost','size'),s=('cost','sum'),m=('cost','mean'),h=('hold_min','median'),dear=('dear','sum')).round(2))
  for c in ['prem30','prem60','prem120','prem300','vs_avg10','slip_pct','spread_pct','iv_rise','over_mid_pct','pos10','nifty60']:
    q=g[c].rank(pct=True);print(c,' '.join(f"{lo:.2f}:n{((q>lo)&(q<=lo+.25)).sum()},med{g[c][(q>lo)&(q<=lo+.25)].median():.2f},avg{g.cost[(q>lo)&(q<=lo+.25)].mean():+.2f},lost{(g.cost[(q>lo)&(q<=lo+.25)]<=0).sum()}" for lo in (0,.25,.5,.75)))
  print('dear',g.groupby('dear').cost.agg(['size','sum','mean',lambda v:(v<=0).sum()]))
P=X[X.book!='thr_x'].pivot_table(index='sig',columns='book',values='cost',aggfunc='first')
print('SHARED BUYS');e=X.groupby('sig').dte.first()==0
for b in B[1:]+['c20_9y']:
  if b not in P or b.startswith('thr'):continue
  for nm,m in(('exp',e),('nor',~e)):
    q=P.loc[m,['c20_9y',b]].dropna() if b!='c20_9y' else P.loc[m,['c20_9y']].dropna();d=(q[b]-q.c20_9y) if b!='c20_9y' else q.c20_9y*0
    own=P.loc[m&P.c20_9y.isna(),b].dropna()
    print(b,nm,'shared',len(q),'made',round(q[b].sum()),'y',round(q.c20_9y.sum()),'differ',(d.abs()>.05).sum(),'better',(d>.05).sum(),'worse',(d<-.05).sum(),'L->W',((q[b]>0)&(q.c20_9y<=0)).sum() if b!='c20_9y' else 0,'W->L',((q[b]<=0)&(q.c20_9y>0)).sum() if b!='c20_9y' else 0,'own',len(own),round(own.sum()))
fam=[b for b in B if not b.startswith('thr')]
Z=P[fam].dropna(subset=['c20_9y']);print('hindsight best sale per buy sum',Z.max(axis=1).sum(),'y',Z.c20_9y.sum(),'all versions lost',(Z.max(axis=1)<=0).sum(),'of',len(Z))
c=['book','day','hm','rr','strike','ask','peak_bid','t_peak','low_bid','cost','hold_min','prem60','prem120','vs_avg10','iv_rise','spread_pct','slip_pct','nifty60','dip60','after10','reason','why','how','dear_n']
U=X.sort_values('book',key=lambda s:s!='c20_9y').drop_duplicates('sig')
S=U[U.how=='STRAIGHT'].nsmallest(16,'cost');print('STRAIGHT');print(S[c].round(2).to_string())
D=U[U.dear&(U.cost<=0)].sort_values('prem60',ascending=False).head(14);print('DEAR LOST');print(D[c].round(2).to_string())
G=X.assign(gb=X.peak_bid-X.cost).sort_values('gb',ascending=False);G=G[G.cost<=0].drop_duplicates('sig').head(12);print('GIVEBACK');print(G[c].round(2).to_string())
print(X[X.book.str.startswith('thr')].groupby('book').agg(n=('cost','size'),s=('cost','sum')))
print(Y.groupby('day').agg(n=('cost','size'),lost=('cost',lambda v:(v<=0).sum()),s=('cost','sum'),str=('how',lambda v:(v=='STRAIGHT').sum())).round(1).to_string())
