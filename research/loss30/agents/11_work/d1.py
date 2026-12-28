import sys,numpy as np,pandas as pd; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
pd.set_option('display.width',250,'display.max_columns',40,'display.max_rows',200)
BK='straddle_spike futures_only random_entry premium_momentum fade_switch fade_switch_r002 fade20 fade60 fade60x fade3x'.split()
F=L.facts(); X=F[F.book.isin(BK)].copy(); X['exp']=X.dte==0
LIM=dict(prem60=0,vs_avg10=0,slip_pct=0,spread_pct=0,iv_rise=0); q=F[F.period=='last30'].drop_duplicates(['day','rr','strike','t_in'])
for k in LIM: LIM[k]=round(float(q[k].quantile(.8)),2)
print(LIM)
for p in('last30','early16'):
    print('==',p); 
    for b in BK:
        x=X[(X.book==b)&(X.period==p)]
        if not len(x): continue
        l=x[x.cost<=0]; s=x[x.how=='STRAIGHT']
        print(f"{b:17} n{len(x):5} lost {len(l):4} ({100*len(l)/len(x):.0f}%) straight {len(s):4} = {100*len(s)/len(x):.0f}% of trades, {100*len(s)/max(1,len(l)):.0f}% of losers, avg {s.cost.mean():+.1f} | gave back(5+) {int(((x.peak_bid>=5)&(x.cost<=0)).sum())} | hold {x.hold_min.median():.1f} | dear {100*x.dear.mean():.0f}% avg {x[x.dear].cost.mean():+.2f} fair {x[~x.dear].cost.mean():+.2f} | expiry n{int(x.exp.sum())} {x[x.exp].cost.mean():+.2f} normal {x[~x.exp].cost.mean():+.2f}")
print('== each dearness measure: dear side / rest, last30'); 
for b in BK[:6]+['ALLDISTINCT']:
    x=X[(X.book==b)&(X.period=='last30')] if b!='ALLDISTINCT' else F[F.period=='last30'].drop_duplicates('trade')
    print(b,' | '.join(f"{k}: {int((x[k]>=v).sum())} lost {100*(x[x[k]>=v].cost<=0).mean():.0f}% str {100*(x[x[k]>=v].how=='STRAIGHT').mean():.0f}% avg {x[x[k]>=v].cost.mean():+.2f} / {100*(x[x[k]<v].cost<=0).mean():.0f}% str {100*(x[x[k]<v].how=='STRAIGHT').mean():.0f}% {x[x[k]<v].cost.mean():+.2f}" for k,v in LIM.items()))
print('== straight losers: what happened before'); 
g=X[X.period=='last30'].groupby(['book','how']); print(g[['cost','hold_min','prem60','vs_avg10','pos10','nifty60','spread_pct','slip_pct','fill_delay','dip60','after10','after10_end']].mean().round(2).assign(n=g.size()).to_string())
print(X[X.how=='STRAIGHT'].groupby(['book',X.reason.str[:14]]).size().to_string())
C='day time book rr strike entry ask cost peak_bid t_peak hold_min prem60 prem300 vs_avg10 pos10 nifty60 spread_pct slip_pct dear_n dip60 after10 reason'.split(); X['time']=pd.to_datetime(X.t_in+19800,unit='s').dt.strftime('%H:%M:%S'); X.reason=X.reason.str[:22]
Y=X[(X.period=='last30')].drop_duplicates('trade')
for b in ['straddle_spike','futures_only','random_entry','premium_momentum','fade_switch','fade20','fade60','fade60x','fade3x']:
    y=Y[Y.book==b]
    for n,z in(('STRAIGHT',y[y.how=='STRAIGHT'].nsmallest(5,'cost')),('DEAR',y[(y.dear)&(y.cost<=0)].nsmallest(5,'cost')),('GAVE BACK',y[(y.peak_bid>=5)&(y.cost<=0)].nlargest(5,'peak_bid'))): print('--',b,n); print(z[C].round(2).to_string(index=False,header=b=='straddle_spike'))
