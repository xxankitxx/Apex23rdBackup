import sys;sys.path.insert(0,'D:/ApexOptions/research/loss30');import tools as L,pandas as pd,numpy as np
pd.set_option('display.width',250,'display.max_columns',40)
X=pd.read_pickle('x.pkl');W=pd.read_pickle('g1.pkl')
for r in(60,80):
    g=W[(W.rule=='E')&(W.x==r)&(W.src=='c20_9y')];g=g.assign(d=g.new-g.old);c=g[g.d.abs()>.01];print('E',r,c.groupby('day').d.agg(['size','sum']).round(1).T.to_string());print(c.sort_values('d')[['day','s','old','new','d']].round(1).iloc[list(range(4))+list(range(-5,0))].to_string(),'without best 3',c.d.sum()-c.d.nlargest(3).sum())
B=X.groupby('book');T=[]
for b,g in B:
    lo=g[g.cost<=0];T.append((b,len(g),len(lo),int((lo.how=='STRAIGHT').sum()),round(lo[lo.how=='STRAIGHT'].cost.sum()),int(lo.how.isin(['UP_10']).sum()),int((lo.how=='UP_5').sum()),int(lo.dear.sum()),int(g.dear.sum()),int(((lo.peak_bid<1)&(lo.t_peak<.5)).sum()),round(lo[lo.how=='STRAIGHT'].after10.median(),1),g.day.nunique(),int((g.groupby('day').cost.apply(lambda v:np.prod(1+v/100))<=1).sum())))
print(pd.DataFrame(T,columns='book trades lost straight straight_sum up10_lost up5_lost dear_lost dear never_up_30s after10_straight days losing_days'.split()).to_string())
Y=X[(X.book=='c20_9y')];E=Y[Y.dte==0]
S=E[E.how=='STRAIGHT'];print('exp straight: hold med',S.hold_min.median(),'after10 back over buy',(S.after10+S.cost>0).sum(),len(S),'prem60',S.prem60.median(),'winners prem60',E[E.cost>0].prem60.median(),'winners dip60',E[E.cost>0].dip60.median(),'straight dip60',S.dip60.median())
for nm,f in(('winners',E[E.cost>0]),('straight',S),('losers',E[E.cost<=0])):print(nm,f[['prem30','prem60','prem120','vs_avg10','slip_pct','spread_pct','iv_rise','pos10','nifty60','ask','minute','delta']].median().round(2).to_dict())
for lab,m in(('ask<40',E.ask<40),('40-60',(E.ask>=40)&(E.ask<60)),('60-80',(E.ask>=60)&(E.ask<80)),('80+',E.ask>=80)):print(lab,m.sum(),'lost',(E.cost[m]<=0).sum(),'straight',(E.how[m]=='STRAIGHT').sum(),round(E.cost[m].mean(),2),'sum',round(E.cost[m].sum()))
print('drop of early buys per day order');E=E.sort_values(['day','t_in']);E['n']=E.groupby('day').cumcount()+1;print(E.groupby(pd.cut(E.n,[0,1,3,6,10,30])).cost.agg(['size','sum','mean',lambda v:(v<=0).sum()]).round(1))
P=X.pivot_table(index='sig',columns='book',values='cost',aggfunc='first');d0=X.groupby('sig').day.first()
print('fx exp: c20_9y best by hindsight; common buys c20_9y/fx/ts/fr');Q=P[['c20_9y','fx_c20_9y','ts_c20_9y','fr_c20_9y']].dropna();print(len(Q),Q.sum().round(1).to_dict(),(Q<=0).sum().to_dict(),Q.max(axis=1).sum(),(Q.max(axis=1)<=0).sum())
r=X[X.how=='STRAIGHT'].drop_duplicates('trade');print('straight distinct trades',len(r),'all distinct losers',X[X.cost<=0].trade.nunique(),X.trade.nunique())
for b in('fx_c20_9y',):
    g=X[X.book==b].sort_values('t_in');gap=g.t_in-g.groupby('day').t_out.shift();q=g[(gap<60)];print('fx buybacks',len(q),'lost',(q.cost<=0).sum(),q.cost.sum(),'straight',(q.how=='STRAIGHT').sum(),'rest',g[~(gap<60)].cost.agg(['size','sum']).tolist(),(g[~(gap<60)].how=='STRAIGHT').sum())
