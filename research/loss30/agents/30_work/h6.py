import sys,numpy as np,pandas as pd
sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
F=L.facts(); f=F[F.period=='last30']
for b in ('apex_edge','fade_switch','c20_9y'):
    for a in ('2026-11-01','2026-11-21'):
        x=f[(f.book==b)&(f.day>=a)]; q=x[x.peak_bid>=5]; print(b,a,len(q),'lost after 5 %',round(100*(q.cost<=0).mean(),1))
Z=pd.read_csv('D:/ApexOptions/research/loss30/agents/30_work/all_books.csv'); print(Z[Z.trades>=20].sort_values('avg',ascending=False)[['book','trades','lost','losing_days','avg','verdict']].head(12).to_string())
p=Z[Z.agent<14]; print(p.verdict.str[:4].value_counts().to_dict(), Z[Z.agent>=14].verdict.str[:4].value_counts().to_dict())
print('losing days count check', (p.trades>0).sum(), 'lost more than half', (p.lost>p.trades/2).sum())
print('rows with best_change empty', p[p.best_change.isna()|p.best_change.astype(str).str.lower().str.startswith(('none','nan','-'))].book.tolist()[:60])
for c in('main_reason_lost','best_change'): print(c,'distinct texts',p[c].nunique(),'of',len(p))
