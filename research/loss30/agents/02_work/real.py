"""second by second: worst straight losers, dear buys, give-backs (books merged)"""
import sys; sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/shadow30/agents/02_work']; import tools as L,pandas as pd,numpy as np
from lib import ff
A=pd.read_pickle('D:/ApexOptions/research/loss30/agents/02_work/feat.pkl'); A=A[A.day.isin(L.L30)]; B=L.B
hm=lambda s:'%02d:%02d:%02d'%(9+s//3600,s%3600//60,s%60)
def show(r):
    D=B.day(r.day); S=ff(D.spot); e=min(k.split('|')[2] for k in D.keys if '|OPT|' in k and k.split('|')[2]>=r.day); k=D.ix[f'NIFTY|OPT|{e}|{int(r.K)}|{r.rr}']; Lp=ff(D.ltp[k]); i=r.i; T=(-300,-120,-60,-30,-10,0,5,10,20,30,60,120,300,600,1200)
    print(f'{r.book[:9]} {r.day} {hm(i)} {int(r.K)}{r.rr} {r.ask:.2f} {r.cost:+.1f}% hold {r.hold:.1f}m peak {r.peak:.1f} level {abs(r.lev):.1f} x120 {r.x120:.1f} back {r.back}s slip {r.slip} iv {r.iv}')
    print('   ','  '.join(f'{t:+d}s {S[max(900,i+t)]:.0f}/{Lp[max(900,i+t)]:.1f}' for t in T if i+t<len(S)))
for bk in(['spot_ft_prem10'],['orb_right'],['orbfade']):
    a=A[A.book.isin(bk)]; print('== STRAIGHT',bk); [show(r) for r in a[a.how=='STRAIGHT'].nsmallest(5,'cost').itertuples()]
    print('== DEAR losers'); [show(r) for r in a[a.cost<=0].nlargest(5,'x120').itertuples()]
    print('== GAVE BACK'); [show(r) for r in a[a.cost<=0].nlargest(5,'peak').itertuples()]
f=A[A.book=='spot_ft_prem10']; print('straight losers: Nifty back inside within',{t:(int(((f.how=='STRAIGHT')&(f.back<t)).sum()),int(((f.how=='WON')&(f.back<t)).sum())) for t in(2,5,10,30,60,300)},f.groupby('how').size().to_dict())
o=A[A.book=='orb_right']; print('ORB',{t:(int(((o.how=='STRAIGHT')&(o.back<t)).sum()),int(((o.how=='WON')&(o.back<t)).sum())) for t in(2,5,10,30,60,300)},o.groupby('how').size().to_dict())
g=f.groupby('day').cost.agg(['size','sum',lambda v:(v<=0).sum()]); print(g.sort_values('sum').head(6)); f=f.sort_values(['day','i'])
f['stopnp']=f.ask*.1/f.delta; o=o.assign(stopnp=o.ask*.1/o.delta); print('Nifty points a -10% stop allows',f.stopnp.describe().round(1).to_dict(),o.stopnp.describe().round(1).to_dict()); print(o.groupby(pd.cut(o.stopnp,[0,18,25,30,99])).cost.agg(['size','mean',lambda v:(v<=0).sum()])); print(f.groupby(pd.cut(f.stopnp,[0,12,18,25,30,99])).cost.agg(['size','mean',lambda v:(v<=0).sum()]))
print('dear tests lost/avg FT'); F=L.facts(); F=F[(F.period=='last30')]
for b in('spot_ft_prem10','spot_orb45','orbfade'):
    x=F[F.book==b]; print(b,'straight&dear',int(((x.how=='STRAIGHT')&x.dear).sum()),'dear lost',int((x.dear&(x.cost<=0)).sum()),'of',int(x.dear.sum()),'slip>1%',int((x.slip_pct>1).sum()),x[x.slip_pct>1].cost.mean(),int((x[x.slip_pct>1].cost<=0).sum()),'iv>=1.5',int((x.iv_rise>=1.5).sum()),x[x.iv_rise>=1.5].cost.mean(),'dip60<=-3',int((x.dip60<=-3).sum()))
