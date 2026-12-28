import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np, pandas as pd
pd.set_option('display.width',250,'display.max_columns',60,'display.max_rows',300)
F=L.facts(); BK=['n01_absorb','n01_release','n01_ctl_price','n01_ctl_flow','n02_relax','n02_ctl_mr','n06_lead','n06_ctl_breadth','n01_ctl_price_ind']
print(list(F.columns)); X=F[F.book.isin(BK)]
print(X.groupby(['period','book']).agg(n=('cost','size'),d=('day','nunique'),lost=('cost',lambda v:(v<=0).sum()),c=('cost','mean')).round(2))
X=X[X.period=='last30'].copy(); print('distinct',X.trade.nunique())
U=X.drop_duplicates(['book','trade'])
X['hold']=(X.t_out-X.t_in)/60
print(X.groupby(['book','how']).agg(n=('cost','size'),c=('cost','mean'),bc=('before_cost','mean'),hold=('hold','median'),tp=('t_peak','median'),a10=('after10','mean'),a10m=('after10','median')).round(2))
print(X.groupby(['book','reason']).cost.agg(['size','mean']).round(2).query('size>4'))
for k in 'prem30 prem60 prem120 prem300 vs_avg10 pos10 slip_pct spread_pct over_mid_pct iv_rise dip30 dip60 ask minute'.split():
    X['q']=X.groupby('book')[k].rank(pct=True).mul(5).clip(upper=4.999).fillna(-1).astype(int)
    print(k); print(X.pivot_table(index='book',columns='q',values='cost',aggfunc='mean').round(2).to_string()); 
R=F[(F.period=='last30')&(F.book=='random_entry')]; print(R[['prem60','slip_pct','dip30','dip60','spread_pct','cost']].describe().round(2)); print(X.groupby('book')[['prem30','prem60','slip_pct','over_mid_pct','dip30','dip60','spread_pct','iv_rise']].median().round(2))
