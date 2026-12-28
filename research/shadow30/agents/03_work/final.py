import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import numpy as np,pandas as pd,datetime as dt,bench30 as Q,bench as B
F=pd.read_pickle('desc.pkl'); W=F[F.w=='30']; hm=lambda x:dt.datetime.fromtimestamp(x).strftime('%H:%M:%S'); rng=np.random.default_rng(2)
for b,g in W.groupby('book'):
    a=Q.daily(g); c=Q.daily(g.assign(m=g.mid),'m'); v=a.values; m=[v[rng.integers(0,len(v),len(v))].mean() for _ in range(2000)]; s=g.groupby('day').cost.sum()
    print(f"{b}: lost {(g.cost<=0).sum()}/{len(g)} days lost {(a<=0).sum()}/{len(a)} before costs {(c<=0).sum()} | per trade before {g.mid.mean():+.2f} after {g.cost.mean():+.2f} | sum before {g.mid.sum():+.0f} after {g.cost.sum():+.0f} | best day {s.idxmax()} {s.max():+.0f}, best2 trades {g.cost.nlargest(2).sum():+.0f} | was10 {int((g.peak_bid>=10).sum())} lost {int(((g.peak_bid>=10)&(g.cost<=0)).sum())} | never +3% among losers {((g.cost<=0)&(g.peak_bid<3)).sum()} was+5 lost {((g.cost<=0)&(g.peak_bid>=5)).sum()} | day mean {v.mean():+.1f} ({np.percentile(m,5):+.1f},{np.percentile(m,95):+.1f})")
    t=g.groupby('day').cost.mean(); tm=[(lambda q:g.set_index('day').loc[list(q)].cost.mean())(rng.choice(a.index,len(a))) for _ in range(300)]; print('   per trade range',np.percentile(tm,[5,95]).round(2))
for w in('30','16'):
    X=F[F.w==w].assign(k=lambda x:x.day+x.rr+x.strike.astype(str)+x.t_in.round(0).astype(str)); p=X[X.book=='spot_dc12_t12'].set_index('k')
    for b in('spot_dc12_t12_nolock','spot_dc12_t12_1130','spot_dc12_t12_r002'):
        n=X[X.book==b].set_index('k'); cm=p.index.intersection(n.index); z=(p.loc[cm].cost-n.loc[cm].cost); z=z[z.abs()>.01]; o=p[~p.index.isin(n.index)]; q=n[~n.index.isin(p.index)]
        print(w,'parent v',b,'same',len(cm),'differ',len(z),'parent better by',round(z.sum(),1),'days',z.index.str[:10].nunique(),'| only parent',len(o),round(o.cost.sum(),1),'on expiry',int(o.exp.sum()),round(o[o.exp].cost.sum(),1),'won',int((o.cost>0).sum()),'| only twin',len(q),round(q.cost.sum(),1))
p=W[W.book=='spot_dc12_t12']; e=p[p.exp]; h=e.t_in.apply(hm); print('expiry by day, all and after 11:30'); print(pd.DataFrame({'all':e.groupby('day').cost.sum(),'after':e[h>='11:30'].groupby('day').cost.sum(),'n':e[h>='11:30'].groupby('day').size()}).round(1))
for d,a,b in(('2026-11-13','11:30:00','12:23:00'),('2026-12-24','12:33:28','12:50:33'),('2026-12-24','14:48:06','14:50:31')):
    g=W[(W.day==d)&(W.t_in.apply(hm)<b)&(W.t_out.apply(hm)>a)]; print('fault',d,a,g[['book','rr','strike','cost']].assign(i=g.t_in.apply(hm),o=g.t_out.apply(hm)).to_string(index=False))
# examples
P=W[W.book.isin(['spot_dc12_t12','spot_dc12_t12_first'])]
c=['day','book','rr','strike','entry','peak_bid','exit','cost','gain_pts','best_pts','quiet','reason']
sh=lambda x:print(x[c].assign(i=x.t_in.apply(hm),o=x.t_out.apply(hm)).round(2).to_string(index=False))
print('worst');sh(P.nsmallest(6,'cost'));print('best');sh(P.nlargest(5,'cost'));print('given back');sh(P[(P.peak_bid>=9)&(P.cost<=0)].nlargest(6,'peak_bid'))
g=P[(P.book=='spot_dc12_t12')&(P.day=='2026-11-27')].sort_values('t_in'); print('27 Nov');sh(g)
