import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench30 as Q, bench as B, pandas as pd, numpy as np
pd.set_option('display.width',250); pd.set_option('display.max_columns',30); pd.set_option('display.max_rows',400)
T=Q.t30(); T['tin']=pd.to_datetime(T.t_in,unit='s').dt.strftime('%H:%M:%S')
for b in ['sq_expand','rev_fbreak','ch_break','adv_expand','itm_vw','noise_brk','ec_noise_brk','summit_turn']:
    x=T[T.book==b]; print('\n',b); print(x.groupby(x.dte==0).cost.agg(['size','mean','sum'])); 
    x=x.assign(er=x['exit'].astype(str).str.split(' ').str[0]); print(x.groupby('er').cost.agg(['size','mean','sum',lambda v:(v<=0).sum()]).round(1))
    print('low hold<2min',(x.hold_min<2).sum(), x[x.hold_min<2].cost.sum().round(1),'| cost paid avg',round((x.ret-x.cost).mean(),2),'| before costs sum',round(x.ret.sum(),1))
    sp=[]; 
    for r in x.itertuples(): D=B.day(r.day); i=D.sec(r.t_in); sp.append((D.spot[i]-r.strike)*(1 if r.rr=='CE' else -1))
    x=x.assign(itm=sp); print(x.groupby(x.dte==0).itm.describe().round(0))
    if len(x)<70: print(x[['day','tin','rr','strike','dte','entry','hold_min','peak_bid','low_bid','cost','er','itm','why']].round(1).to_string())
