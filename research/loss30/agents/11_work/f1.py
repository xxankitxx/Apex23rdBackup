import sys,warnings,numpy as np,pandas as pd; warnings.filterwarnings('ignore'); sys.path.insert(0,'D:/ApexOptions/research/loss30/agents/11_work'); from y1 import *
F=L.facts(); F=F[~((F.day=='2026-11-13')&F.minute.between(134,189))].copy(); F['excess']=F.prem60-F.delta.abs().fillna(.55)*F.nifty60/(F.entry/(1+F.prem60/100))*100
F['ts']=F.t_in.round(); U=F.drop_duplicates(['day','rr','strike','ts']).copy(); odd=set(L.L30[::2])
Y=pd.read_pickle(O+'y.pkl'); Y['excess']=Y.prem60-.55*Y.nifty60/(Y.ask/(1+Y.prem60/100))*100; Y['period']=np.where(Y.day.isin(L.L30),'last30','early16')
def sh(n,x,c): 
    if not len(x): return f"{n} none"
    w=x.groupby('day')[c].agg(['sum','size']); r=np.random.default_rng(1); i=r.integers(0,len(w),(2000,len(w))); q=w['sum'].values[i].sum(1)/w['size'].values[i].sum(1); return f"{n:24} n{len(x):6} days {len(w):2} lost {100*(x[c]<=0).mean():.0f}% avg {x[c].mean():+.2f} ({np.percentile(q,5):+.2f} to {np.percentile(q,95):+.2f})"
print('ALL BOOKS, distinct buys, own exits; then random buys with 10-min sale and 12-pt trail')
for p in('last30','early16'):
    u=U[U.period==p]; y=Y[Y.period==p]
    for e in(True,False):
        a=u[(u.dte==0)==e]; b=y[y.exp==e]; print('==',p,'expiry' if e else 'normal')
        for nm,k,cuts in(('unexplained rise','excess',(-99,-2,0,2,4,6,99)),('spread','spread_pct',(0,.15,.25,.4,9))):
            for lo,hi in zip(cuts[:-1],cuts[1:]):
                n=f"{nm} {lo} to {hi}"; print(sh(n,a[(a[k]>lo)&(a[k]<=hi)],'cost'),'|',sh('rnd10',b[(b[k]>lo)&(b[k]<=hi)],'t10'),'|',sh('rndTr',b[(b[k]>lo)&(b[k]<=hi)],'tr'))
R=pd.read_csv(O+'rules.csv'); R['p']=np.where(R.day.isin(L.L30),'30','16')
for i,s,b in((1,6,'premium_momentum'),(2,.4,'premium_momentum'),(5,7,'straddle_spike'),(5,3,'straddle_spike'),(4,20,'fade_switch'),(3,8,'fade_switch')):
    q=R[(R.idea==i)&(R.setting==s)&(R.book==b)]; print(i,s,b,{p:(int(x.changed_trades.sum()),int((x.changed_trades>0).sum())) for p,x in q.groupby('p')})
T=[('2026-12-01','14:13:19','straddle_spike'),('2026-12-22','13:36:40','straddle_spike'),('2026-12-22','13:21:24','straddle_spike'),('2026-12-08','14:25:10','premium_momentum'),('2026-12-15','14:38:09','premium_momentum'),('2026-12-08','14:29:45','premium_momentum'),('2026-12-08','13:13:29','futures_only'),('2026-12-22','10:04:17','futures_only'),('2026-12-15','11:18:07','random_entry'),('2026-12-22','14:19:28','fade_switch'),('2026-12-22','13:20:19','fade_switch'),('2026-11-19','10:33:00','fade60'),('2026-11-23','09:33:00','fade3x')]
F['time']=pd.to_datetime(F.t_in+19800,unit='s').dt.strftime('%H:%M:%S')
for d,t,b in T:
    r=F[(F.day==d)&(F.time==t)&(F.book==b)].iloc[0]; D=B.day(d); k=D.ix[B.key(r)]; i=D.sec(r.t_in); print(f"{d} {t} {b} {int(r.strike)} {r.rr} cost {r.cost:+.1f} excess {r.excess:+.1f} spread {r.spread_pct:.2f} slip {r.slip_pct:.2f} regime {r.regime} exit {r.reason[:25]} hold {r.hold_min}")
    print('   ',' '.join(f"{o:+d}s:{D.ltp[k,i+o]:.2f}/{D.spot[i+o]:.0f}" for o in(-300,-120,-60,-30,-10,-3,0,3,10,30,60,120,300,600)))
