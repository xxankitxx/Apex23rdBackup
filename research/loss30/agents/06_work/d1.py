import sys,re; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
BK='t28_ts t28_fill t28_core_fill t28_d46_fill t28_gap_ts t28_ivfall t28_bidpile t28_st20 t28_fwd t28_mh15 t28_tt8'.split()
F=L.facts(); M=pd.read_pickle('D:/ApexOptions/research/shadow30/agents/06_work/meta.pkl')
x=F[F.book.isin(BK)].copy(); x['k']=x.t_in.round(3); M['k']=M.t_in.round(3)
x=x.merge(M.drop(columns='t_in').drop_duplicates(['day','book','k']),on=['day','book','k'],how='left')
x['kind']=np.where(x.ep_type.eq('SPOT-RETEST-FILL'),'fill',np.where(x.ep_type.eq('SPOT-PULLBACK'),'pb','ret'))
m=x.why_full.fillna('').str.extract(r'(high|low) ([\d.]+) and held \(([+-][\d.]+) pts'); x['lvl']=m[1].astype(float)
x['strong']=x.why_full.fillna('').str.extract(r'running (\d+)')[0].astype(float)
x.to_pickle('D:/ApexOptions/research/loss30/agents/06_work/X.pkl')
def s(g): 
    c=g.cost; h=g.how.value_counts(); return pd.Series(dict(n=len(g),lost=(c<=0).sum(),avg=c.mean(),gross=g.before_cost.mean(),straight=h.get('STRAIGHT',0),su=h.get('SMALL_UP',0),u5=h.get('UP_5',0),u10=h.get('UP_10',0),conly=g.costs_only.sum(),dear=g.dear.sum(),dear_avg=c[g.dear].mean(),fair_avg=c[~g.dear].mean(),slip=g.slip_pct.mean(),spr=g.spread_pct.mean(),over=g.over_mid_pct.mean(),rise60=g.prem60.mean(),av10=g.vs_avg10.mean(),hold=g.hold_min.median())).round(2)
for p in ['last30','early16']:
    print(p); print(x[x.period==p].groupby(['book','kind']).apply(s).to_string())
    d=x[x.period==p].drop_duplicates('trade'); print('DISTINCT'); print(d.groupby('kind').apply(s).to_string())
d=x[x.period=='last30'].drop_duplicates('trade')
print(d[d.kind=='fill'].groupby('how')[['cost','low_bid','peak_bid','t_peak','after10','prem60','vs_avg10','iv_rise','slip_pct','nifty60','hold_min']].median().round(2))
for c in ['prem30','prem60','prem120','prem300','vs_avg10','pos10','slip_pct','spread_pct','over_mid_pct','iv_rise','nifty60','score']:
  for k in ['fill','pb','ret']:
    g=d[d.kind==k]; g=g[g[c].notna()]
    if len(g)<50: continue
    q=pd.qcut(g[c].rank(method='first'),5,labels=False); o=g.day.map({y:i%2 for i,y in enumerate(L.L30)})
    print(c,k,'fifths',g.groupby(q).cost.mean().round(2).tolist(),'lost%',(g.groupby(q).cost.apply(lambda v:(v<=0).mean()*100)).round(0).tolist(),'top cut',round(g[c].quantile(.8),2),'odd top',round(g[(q==4)&(o==0)].cost.mean(),2),'even top',round(g[(q==4)&(o==1)].cost.mean(),2))
