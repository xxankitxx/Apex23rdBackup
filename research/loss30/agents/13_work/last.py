import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
X=pd.read_pickle('X.pkl'); A=pd.read_pickle('alone.pkl'); rng=np.random.default_rng(2); X3=X[X.period=='last30']
q=X3[X3.book.isin(['p02_clock','p02_top1','p05_adaptive'])&(X3.burst>=6)].drop_duplicates('trade')
print('forecast+burst6 by day',q.groupby('day').cost.agg(['size','mean']).round(2).T.to_string()); print('sides',q.rr.value_counts().to_dict(),'by book',X3[X3.burst>=6].groupby('book').cost.agg(['size','mean']).round(2).T.to_string())
a=A[(A.n==6)]; 
for w in (300,1200,99999):
    M=[]; T=[]
    for r in q.itertuples():
        m=a[(a.day==r.day)&((a.i-r.i).abs()<=w)&(a.side==r.rr)]
        if len(m): M.append(m.cost.mean()); T.append(r.cost)
    print('matched no-signal bursts, same side within',w,'s: matched',len(M),'signal',round(np.mean(T),2),'no signal',round(np.mean(M),2))
s=q.nlargest(5,'cost').cost.sum(); print('without best 5 trades',round((q.cost.sum()-s)/(len(q)-5),2))
# stops against wobble
P=X3[X3.book.str.startswith('p0')].drop_duplicates('trade')
for lo,hi in((0,1.5),(1.5,2.5),(2.5,5),(5,99)):
    p=P[(P.noise>=lo)&(P.noise<hi)]; st=p[p.reason.str.startswith('STOP')]; tg=p[p.reason.str.startswith('TARGET')]
    print('wobble',lo,hi,'n',len(p),'days',p.day.nunique(),'avg',round(p.cost.mean(),2),'lost',round((p.cost<=0).mean(),2),'| stops',len(st),round(st.cost.mean(),2),'worse than -8:',int((st.cost<-8).sum()),'| targets',len(tg),round(tg.cost.mean(),2))
print('p05 bought and sold within 10 s',(X3[X3.book=='p05_adaptive'].hold_min*60<=10).sum(),X3[(X3.book=='p05_adaptive')&(X3.hold_min*60<=10)].cost.mean())
z=X3[X3.cap>=2].drop_duplicates('trade'); print('paid 2 % or more over the signal',len(z),'lost',(z.cost<=0).sum(),z.cost.mean(),z.dte.value_counts().to_dict(), 'cap>=5',(z.cap>=5).sum(), z[z.cap>=5].cost.mean())
for c in(1,2,3): 
    z=X3[X3.cap>=c].drop_duplicates('trade'); g=z.groupby('day').cost.sum(); print('cap>=',c,len(z),z.day.nunique(),'avg',round(z.cost.mean(),2),'no best day',round(z[z.day!=g.idxmax()].cost.mean(),2))
# straight losers: how the entry differs from winners, rank test by day
U=X3.drop_duplicates('trade'); 
for m in('burst','cap','noise','lean','tick','prem300','vs_avg10','pos10','spread_pct','iv_rise','minute'):
    v=[]
    for d,g in U.groupby('day'):
        s=g[g.how=='STRAIGHT'][m].dropna(); w=g[g.cost>0][m].dropna()
        if len(s)>5 and len(w)>5: r=pd.concat([w,s]).rank().values; v.append((r[:len(w)].sum()-len(w)*(len(w)+1)/2)/(len(w)*len(s)))
    v=np.array(v); print('winner ranks above straight loser',m,round(100*v.mean(),1),'% days above 50:',(v>.5).sum(),'of',len(v))
# WIDE 8 on the two control books, one of each trade
w=X3[X3.book.isin(['s01_ctl_cash','s01_ctl_sfut'])].sort_values('t_in'); w=w[w.groupby(['day','key']).t_in.diff().fillna(99)>5]; g=w.groupby('day').wide8.agg(['sum','size']); v=g.values; i=rng.integers(0,len(v),(3000,len(v))); k=v[i].sum(1); k=k[:,0]/k[:,1]; dl=sorted(g.index)
print('WIDE8 both controls distinct',len(w),'avg',round(w.wide8.mean(),2),'range',np.percentile(k,[5,95]).round(2),'no best day',round(w[w.day!=g['sum'].idxmax()].wide8.mean(),2),'odd/even',round(w[w.day.isin(dl[::2])].wide8.mean(),2),round(w[w.day.isin(dl[1::2])].wide8.mean(),2),'old',round(w.cost.mean(),2))
for b in(None,'p02_top1','s01_ctl_cash','p05_adaptive','p02_ctl_mom','p02_clock','s01_transmit','s03_recruit'):
    r=L.show(L.acct(['apex_edge','orb_right']+([b] if b else []))); print({k:r[k] for k in('pool','losing_days','trades','lost','avg_trade','avg_day','mid_day','without_best3')})
D=pd.read_pickle('X.pkl'); print('early burst6 forecast',len(D[(D.period=='early16')&D.book.str.startswith('p0')&(D.burst>=6)]))
