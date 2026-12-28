import sys,json; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np
F=L.facts(); D=F[F.book.str.startswith('spot_dc12')].copy(); print('distinct',D.drop_duplicates('trade').groupby('period').size().to_dict())
U=D.sort_values('book').drop_duplicates('trade'); U=U.assign(fam=np.where(U.ep_type.str.contains('RETEST'),'retest','first')); print(U.groupby(['period','fam']).size())
U['zero']=U.dte==0
def c(x): return pd.Series(dict(n=len(x),lost=int((x.cost<=0).sum()),days=x.day.nunique(),before=x.before_cost.mean(),cost=x.cost.mean(),avgwin=x.cost[x.cost>0].mean(),avgloss=x.cost[x.cost<=0].mean(),hold=x.hold_min.median(),straight=(x.how=='STRAIGHT').sum(),sstr=x.cost[x.how=='STRAIGHT'].sum(),sall=x.cost.sum()))
pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',300)
print(U.groupby(['period','fam','zero']).apply(c).round(2)); print(U.groupby(['period',U.how.rename('h')]).apply(c).round(2))
L3=U[U.period=='last30']
for b in ['hold_min','slip_pct','spread_pct','over_mid_pct','prem30','prem60','prem300','vs_avg10','pos10','iv_rise','fill_delay','dip30','nifty60','entry','minute','delta']:
    for z in (False,True):
        r=[]
        for p in('last30','early16'):
            x=U[(U.period==p)&(U.zero==z)&U[b].notna()]
            if len(x)<50: continue
            q=pd.qcut(x[b].rank(method='first'),5,labels=False); g=x.groupby(q)
            r.append(p+' '+' | '.join(f"{a:.2f}:{c1:+.2f}({s:.0%})" for a,c1,s in zip(g[b].median(),g.before_cost.mean(),g.how.apply(lambda v:(v=='STRAIGHT').mean()))))
        print(b,'EXP' if z else 'NORM',' || '.join(r))
print(L3.groupby('dear_n').apply(c).round(2)); print(U.groupby(['period','dte']).apply(c).round(2))
# overlaps
X=D[D.period=='last30'].groupby('trade').book.nunique().value_counts(); print(X.to_dict())
U.to_pickle('U.pkl')
