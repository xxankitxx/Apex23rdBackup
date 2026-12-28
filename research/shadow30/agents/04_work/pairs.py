"""Twins: trade against trade on the same entry, and day against day."""
import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, pandas as pd, numpy as np
T0=pd.concat([Q.t30().assign(p='30'),Q.early().assign(p='e')]); BK='spot_dual spot_dual_rg spot_dual_lvl lvl_trail lvl_trail_re lvl_trail_rx lvl_trail_rx_c10 lvl_trail_rx_be lvl_trail_be'.split()
T0=T0[T0.book.isin(BK)]
def m(a,b,p):
    x=T0[(T0.book==a)&(T0.p==p)].copy(); y=T0[(T0.book==b)&(T0.p==p)].copy()
    used=set(); pr=[]
    for r in x.itertuples():
        c=y[(y.day==r.day)&(y.strike==r.strike)&(y.rr==r.rr)&((y.t_in-r.t_in).abs()<=3)]
        if len(c): pr.append((r.Index,c.index[0])); used.add(c.index[0])
    X=x.loc[[i for i,_ in pr]]; Y=y.loc[[j for _,j in pr]]; df=Y.cost.values-X.cost.values; ch=np.abs(X.t_out.values-Y.t_out.values)>3
    ox=x.drop([i for i,_ in pr]); oy=y.drop([j for _,j in pr]); j=Q.judge(x,y)
    print(f"[{p}] {a} -> {b}: same buy {len(pr)}, sold differently {ch.sum()} on {X.day[ch].nunique()} days: better {(df[ch]>0).sum()} worse {(df[ch]<0).sum()} sum {df[ch].sum():+.1f} (losers->winners {((X.cost.values<=0)&(Y.cost.values>0)&ch).sum()}, winners->losers {((X.cost.values>0)&(Y.cost.values<=0)&ch).sum()}) | only in first {len(ox)} sum {ox.cost.sum():+.1f} | only in second {len(oy)} sum {oy.cost.sum():+.1f} | day gain {j['day_gain']} {j['range90']} odd {j['odd']} even {j['even']} w/o best {j['gain_without_best_day']} better/worse {j['days_better']}/{j['days_worse']}")
P=[('spot_dual','spot_dual_rg'),('spot_dual_rg','spot_dual_lvl'),('spot_dual_lvl','lvl_trail'),('lvl_trail','lvl_trail_re'),('lvl_trail_re','lvl_trail_rx'),('lvl_trail_rx','lvl_trail_rx_c10'),('lvl_trail','lvl_trail_be'),('lvl_trail_rx','lvl_trail_rx_be'),('spot_dual','lvl_trail')]
for a,b in P:
    m(a,b,'30'); m(a,b,'e')
# identical trades
A=T0[T0.p=='30'].copy(); A['k']=A.day+'|'+A.rr+A.strike.astype(str)+'|'+A.t_in.round(-1).astype(str)+'|'+A.t_out.round(-1).astype(str)
S={b:set(A[A.book==b].k) for b in BK}; print(pd.DataFrame({a:{b:round(100*len(S[a]&S[b])/len(S[a])) for b in BK} for a in BK}).to_string())
D=A.drop_duplicates(['day','rr','strike','t_in']); print('distinct buys',len(D),'distinct trades',A.k.nunique())
A['key2']=A.day+A.rr+A.strike.astype(str)+(A.t_in/3).round().astype(str); print('distinct buys within 3s',A.key2.nunique(), 'expiry',A[A.dte==0].key2.nunique(),'normal',A[A.dte>0].key2.nunique())
