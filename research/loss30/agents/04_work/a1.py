import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np
pd.set_option('display.width',250); pd.set_option('display.max_columns',40); pd.set_option('display.max_rows',400)
P=['lvl_trail','lvl_trail_re','lvl_trail_rx','lvl_trail_rx_c10','spot_dual_lvl','spot_dual_rg','spot_dual','lvl_trail_be','lvl_trail_rx_be']
F=L.facts(); f=F[F.book.isin(P)].copy(); f['o']=f.book.map({b:i for i,b in enumerate(P)})
f['buy']=f.groupby(['day','rr','strike',f.t_in.round()]).ngroup()
# distinct buys within 3 s
f=f.sort_values(['day','rr','strike','t_in']); g=(f.day+f.rr+f.strike.astype(str)); new=(g!=g.shift())|(f.t_in-f.t_in.shift()>3); f['buy']=new.cumsum()
f.to_pickle('D:/ApexOptions/research/loss30/agents/04_work/fam.pkl')
u=f.sort_values('o').drop_duplicates('buy'); 
def c(x): return pd.Series(dict(n=len(x),days=x.day.nunique(),lost=(x.cost<=0).sum(),avg=x.cost.mean(),before=x.before_cost.mean(),straight=(x.how=='STRAIGHT').sum(),ld=0)).round(2)
print('distinct buys',u.groupby('period').size())
u['exp']=u.dte==0; print(u.groupby(['period','exp','how']).cost.agg(['size','sum','mean']).round(1)); u['ii']=1
for k in (['period'],['period','exp'],['period','exp','dear'],['period','ep_type'],['period','exp','rr']): print(u.groupby(k).apply(c),'\n')
l=u[u.period=='last30']; l=l.assign(per=pd.cut(l.minute,[0,45,75,105,165,225,285,400]))
print(l.groupby(['exp','per'],observed=True).apply(c))
# all versions of a buy: does every exit lose?
v=f[f.period=='last30'].groupby('buy').cost.agg(['max','min','size']); print('buys lost in every version',(v['max']<=0).sum(),'won in every',(v['min']>0).sum(),'mixed',((v['max']>0)&(v['min']<=0)).sum())
q=['slip_pct','spread_pct','prem30','prem60','prem120','prem300','vs_avg10','pos10','iv_rise','over_mid_pct','fill_delay','iv_in']
for e in (0,1):
  x=l[l.exp==bool(e)]; print('exp',e)
  for k in q:
    y=x.dropna(subset=[k]); r=y.assign(b=pd.qcut(y[k],4,duplicates='drop')).groupby('b',observed=True).cost.agg(['size','mean',lambda v:(v<=0).sum()]).round(2)
    print(k, ' | '.join(f"{i}: n{int(a.iloc[0])} {a.iloc[1]} L{int(a.iloc[2])}" for i,a in r.iterrows()), 'corr',round(y[k].corr(y.cost,method='spearman'),2))
