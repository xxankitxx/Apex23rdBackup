from sets import *
import datetime as dt
T=Q.t30(); T=T[T.book.isin(BK)]; k=lambda q:q.day+' '+q.rr+q.strike.astype(int).astype(str)+' '+(q.t_in/3).round().astype(int).astype(str)
T['k']=k(T); P=T.pivot_table(index='k',columns='book',values='cost',aggfunc='first'); hm=lambda t:dt.datetime.fromtimestamp(t).strftime('%H:%M:%S')
def show(kk):
    q=T[T.k==kk].drop_duplicates('t_out')
    for r in q.itertuples():
        D=B.day(r.day); i,j=D.sec(r.t_in),D.sec(r.t_out); s=D.ix[B.key(r)]; sp=D.spot; print(f"  {r.day} {hm(r.t_in)}-{hm(r.t_out)} {r.book:16} {int(r.strike)}{r.rr} buy ask {D.ask[s,i]:.2f} sell bid {D.bid[s,j]:.2f} net {r.cost:+.1f} | best bid {np.nanmax(D.bid[s,i:j+1]):.2f} | Nifty {sp[i]:.1f}>{sp[j]:.1f} range {np.nanmin(sp[i:j+1]):.1f}-{np.nanmax(sp[i:j+1]):.1f} | {r.reason[:75]}")
d=(P.spot_dual_lvl-P.spot_dual_rg).dropna().sort_values(); print('LEVEL SALE worst / best'); [show(x) for x in list(d.index[:4])+list(d.index[-4:])]
d=(P.lvl_trail-P.spot_dual_lvl).dropna().sort_values(); print('-10% stop and gain trail worst / best'); [show(x) for x in list(d.index[:4])+list(d.index[-4:])]
d=(P.lvl_trail_be-P.lvl_trail).dropna().sort_values(); print('+8/+2 floor worst / best'); [show(x) for x in list(d.index[:3])+list(d.index[-3:])]
print('worst'); [show(x) for x in P.spot_dual.sort_values().index[:4]]
# re-entry rules: which buys do the rules remove
a=T[(T.book=='lvl_trail')]; b=T[T.book=='lvl_trail_re']; c=a[~a.k.isin(set(b.k))]; print(c.groupby('day').cost.agg(['size','sum']))
