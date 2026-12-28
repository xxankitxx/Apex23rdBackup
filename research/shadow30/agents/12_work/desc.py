from lib import *
T=Q.t30(); T=T[T.book.isin(BK)]; T['gross']=T.cost+.30+T.spread_pct; r=np.random.default_rng(5)
fault=((T.day=='2026-11-13')&(pd.to_datetime(T.t_out,unit='s')>'2026-11-13 06:00')&(pd.to_datetime(T.t_in,unit='s')<'2026-11-13 06:53'))|((T.day=='2026-12-24')&(pd.to_datetime(T.t_out,unit='s')>'2026-12-24 07:03:28')&(pd.to_datetime(T.t_in,unit='s')<'2026-12-24 07:20:33'))
for b,g in T.groupby('book'):
    dn=daily(g.assign(i=g.t_in)); gd=daily(g.assign(i=g.t_in,cost=g.gross)); f=g[fault[g.index]]
    print(f"{b:18} n{len(g)} lost {(g.cost<=0).sum()} | before costs {g.gross.mean():+.2f}, up days before {(gd>0).sum()}/{len(gd)}, after {(dn>0).sum()} | costs {(g.gross-g.cost).mean():.2f}, lost only to costs {((g.gross>0)&(g.cost<=0)).sum()} | sum before {g.gross.sum():+.0f} after {g.cost.sum():+.0f} | best 2 trades {g.cost.nlargest(2).sum():+.1f} best day {g.groupby('day').cost.sum().max():+.1f} worst day {g.groupby('day').cost.sum().min():+.1f} ({g.groupby('day').cost.sum().idxmin()}) | was+5 lost {((g.peak_bid>=5)&(g.cost<=0)).sum()} never up 1% {((g.peak_bid<1)&(g.cost<=0)).sum()} | fault trades {len(f)} sum {f.cost.sum():+.1f} | expiry day n{(g.dte==0).sum()} avg {g[g.dte==0].cost.mean():+.2f} other {g[g.dte!=0].cost.mean():+.2f}")
print('real book less its comparison, same days, before costs, day-resampled 90 %')
for a,b in(('n01_absorb','n01_ctl_price'),('n01_release','n01_ctl_price'),('n01_absorb','n01_ctl_flow'),('n01_release','n01_ctl_flow'),('n02_relax','n02_ctl_mr'),('n06_lead','n06_ctl_breadth'),('n01_ctl_price','n01_ctl_price_ind')):
    x,y=T[T.book==a],T[T.book==b]; ds=sorted(set(x.day)&set(y.day)); A=x.groupby('day').cost.agg(['sum','count']).reindex(ds).values; C=y.groupby('day').cost.agg(['sum','count']).reindex(ds).values
    k=r.integers(0,len(ds),(3000,len(ds))); z=A[k,0].sum(1)/A[k,1].sum(1)-C[k,0].sum(1)/C[k,1].sum(1); dd=A[:,0]/A[:,1]-C[:,0]/C[:,1]
    print(a,'-',b,len(ds),'days',round(A[:,0].sum()/A[:,1].sum(),2),'vs',round(C[:,0].sum()/C[:,1].sum(),2),'gap',round(A[:,0].sum()/A[:,1].sum()-C[:,0].sum()/C[:,1].sum(),2),np.percentile(z,[5,95]).round(2),'better on',int((dd>0).sum()))
c=lambda b:set(zip(T[T.book==b].day,T[T.book==b].t_in.round())); print('twins',len(c('n01_ctl_price')&c('n01_ctl_price_ind')))
R=pd.read_csv(W+'data/real.csv'); R['net']=R.cost
print(T.sort_values('cost').groupby('book').head(3)[['book','day','t_in','t_out','rr','strike','ask','exit','peak_bid','low_bid','cost','reason','max_age']].assign(t_in=lambda x:pd.to_datetime(x.t_in+19800,unit='s').dt.strftime('%H:%M:%S'),t_out=lambda x:pd.to_datetime(x.t_out+19800,unit='s').dt.strftime('%H:%M:%S')).sort_values('book').to_string())
f=T[(T.book=='n06_lead')&T.reason.str.startswith('FRAG')].sort_values('after10',ascending=False).head(4); print(f[['day','t_in','t_out','rr','strike','ask','exit','cost','after10','after10_end']].assign(t_in=lambda x:pd.to_datetime(x.t_in+19800,unit='s').dt.strftime('%H:%M:%S')).to_string())
