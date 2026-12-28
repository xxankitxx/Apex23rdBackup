import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np
pd.set_option('display.width',250); pd.set_option('display.max_columns',50); pd.set_option('display.max_colwidth',70)
F=L.facts()
BK='s03_recruit p05_adaptive p02_clock p02_ctl_mom p02_top1 s01_transmit s01_ctl_sfut s01_ctl_cash'.split()
f=F[F.book.isin(BK)&(F.period=='last30')].copy(); f['L']=f.cost<=0
f['rs']=f.reason.astype(str).str.replace(r'[-+]?\d+\.?\d*','#',regex=True).str.slice(0,38)
print(f.groupby('book').apply(lambda x:pd.Series(dict(n=len(x),lost=x.L.sum(),straight=(x.how=='STRAIGHT').sum(),small=(x.how=='SMALL_UP').sum(),up5=x.how.isin(['UP_5','UP_10']).sum(),co=x.costs_only.sum(),avg=x.cost.mean(),before=x.before_cost.mean(),win=x[~x.L].cost.mean(),lose=x[x.L].cost.mean(),hold=x.hold_min.mean(),dear=x.dear.sum(),dearlost=(x.dear&x.L).sum(),dearavg=x[x.dear].cost.mean(),fairavg=x[~x.dear].cost.mean(),spread=x.spread_pct.mean(),over=x.over_mid_pct.mean(),slip=x.slip_pct.mean(),a10=x.after10.mean()))).round(2).T.to_string())
g=f.groupby(['book','rs']).agg(n=('cost','size'),lost=('L','sum'),avg=('cost','mean'),bef=('before_cost','mean'),sum=('cost','sum'),hold=('hold_min','median'),af=('after10_end','mean'))
print(g[g.n>=8].round(2).to_string())
S=f[f.how=='STRAIGHT']
print(S.groupby(['book','rs']).agg(n=('cost','size'),avg=('cost','mean'),sum=('cost','sum'),hold=('hold_min','median'),after10=('after10','mean'),end=('after10_end','mean')).query('n>=8').round(2).to_string())
# distinct straight losers: size bands
D=f.sort_values('t_in').drop_duplicates('trade'); 
print('distinct',len(D),D.L.sum(),(D.how=='STRAIGHT').sum()); s=D[D.how=='STRAIGHT']
print(pd.cut(s.cost,[-99,-10,-5,-2,-1,-.5,0]).value_counts().sort_index())
print('nifty 60s before, aligned with side: straight/others'); f['al']=f.nifty60*np.where(f.rr=='CE',1,-1)
for m in ('prem30','prem60','prem120','prem300','vs_avg10','pos10','slip_pct','spread_pct','over_mid_pct','iv_rise','al','iv_in','minute','dear_n'):
    q=f[m].rank(pct=True); b=np.minimum((q*5).fillna(-1).astype(int),4)
    print(m,[(k,len(x),round(x[m].median(),2),round(x.cost.mean(),2),round(x.before_cost.mean(),2),round((x.how=='STRAIGHT').mean()*100),round(100*x.L.mean())) for k,x in f.groupby(b)])
print(f.groupby(['book','dte']).cost.agg(['size','mean','sum']).round(2).unstack(0).to_string())
