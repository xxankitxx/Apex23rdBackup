import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',400)
F=L.facts(); print(list(F.columns)); BK='sq_expand rev_fbreak ch_break adv_expand itm_vw ec_noise_brk noise_brk summit_turn'.split()
X=F[F.book.isin(BK)].copy(); print(X.groupby(['period','book']).cost.agg(['size','mean']))
T=X[X.period=='last30']; T['tm']=pd.to_datetime(T.t_in+19800,unit='s').dt.strftime('%H:%M:%S')
exp=T.day==T.expiry; T['x']=exp
c=['day','tm','rr','strike','ask','cost','how','peak_bid','low_bid','t_peak','hold_min' if 'hold_min' in T else 'minute','after10','prem30','prem60','prem300','vs_avg10','pos10','slip_pct','spread_pct','iv_rise','dip60','dear_n']
for b in BK:
    t=T[T.book==b]; print('\n==',b,len(t),'lost',(t.cost<=0).sum()); print(t.groupby(['x','how']).cost.agg(['size','sum']).round(0).T.to_string())
    print('dear lost',((t.dear)&(t.cost<=0)).sum(),'of',t.dear.sum())
    for k in ['prem60','prem300','vs_avg10','pos10','slip_pct','spread_pct','iv_rise','minute']:
        try: q=pd.qcut(t[k],4,duplicates='drop'); print(k, t.groupby(q,observed=True).cost.agg(['size','mean','median']).round(1).to_string().replace('\n',' | ')[:330])
        except Exception as e: print(k,e)
    if b!='adv_expand': print(t[t.how=='STRAIGHT'].sort_values('cost')[c].head(9).round(2).to_string())
print(T[(T.book=='adv_expand')&(T.how=='STRAIGHT')].sort_values('cost')[c].round(2).to_string())
