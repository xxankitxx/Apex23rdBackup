import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench30 as Q, bench as B, pandas as pd, numpy as np
BK=['sq_expand','rev_fbreak','ch_break','adv_expand','itm_vw','ec_noise_brk','noise_brk','summit_turn','random_entry']
T=Q.t30(); E=Q.early(); print(list(T.columns)); print(Q.L30)
mid=lambda x:None
for b in BK:
    x=T[T.book==b]; d=Q.daily(x)
    # before costs: last price to last price approx = ret col
    print('\n==',b,Q.card(x),'gross avg',round(x.ret.mean(),2),'sum',round(x.cost.sum(),1),'exp days',x.groupby('day').size().to_dict())
    print(d.round(1).to_dict())
    col=[c for c in ('exit_reason','why','exit','reason_out') if c in x]
    if col: print(x.groupby(col[0]).cost.agg(['size','mean','sum','min','max']).round(1))
    l=x[x.cost<=0]; print('losers: never +3:',(l.peak_bid<3).sum(),' 3-10:',((l.peak_bid>=3)&(l.peak_bid<10)).sum(),' >=10:',(l.peak_bid>=10).sum())
print({b:len(E[E.book==b]) for b in BK})
