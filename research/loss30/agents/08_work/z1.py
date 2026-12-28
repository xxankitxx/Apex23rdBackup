import sys;sys.path.insert(0,'D:/ApexOptions/research/loss30');import tools as L,pandas as pd,numpy as np,csv
pd.set_option('display.width',250,'display.max_columns',40);F=pd.read_pickle('feat.pkl');X=pd.read_pickle('x.pkl');dd=lambda v:((1+v/100).prod()-1)*100
import time;F['hm']=F.t_in.map(lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800)))
Y=F[F.book=='c20_9y'].merge(X[X.book=='c20_9y'][['day','hm','sig']],on=['day','hm'],how='left')
Z=Y[(Y.dte==0)&(Y.period=='last30')].sort_values('res',ascending=False);print(Z.head(18)[['day','hm','rr','strike','ask','res','prem60','nifty60','spread_pct','cost','peak_bid','how']].round(1).to_string())
print(F[(F.period=='last30')&F.hm.isin(['13:46:14','14:37:37','14:21:06','13:19:21','12:33:04','14:29:15','10:15:05','12:04:42','14:40:42','09:16:02','11:20:08','10:32:23'])][['book','day','hm','rr','ask','res','prem60','cost','marg']].round(1).to_string())
g=X.assign(gb=X.peak_bid-X.cost);g=g[(g.book!='c20_8x')];print('biggest falls from best even if won');print(g.sort_values('gb',ascending=False).drop_duplicates('sig').head(8)[['book','day','hm','rr','strike','ask','peak_bid','t_peak','cost','reason']].round(1).to_string())
R=[list(r) for r in csv.reader(open('rules_a.csv')) if r[0]!='A exp'];R=[[r[0][0]]+r[1:] for r in R]
for b,p in(('c20_9x','early16'),('c20_9y','early16'),('random_entry','early16')):
    x=F[(F.book==b)&(F.period==p)]
    for nm,xs,f in(('A',(4,7,10),lambda q,v:q.res>=v),('B',(0,5,10),lambda q,v:q.marg<v),('F',(.25,.30,.35),lambda q,v:(q.dte==0)&(q.spread_pct>=v))):
        if b=='random_entry' and nm!='A':continue
        for v in xs:
            for d,q in x.groupby('day'):m=f(q,v);R.append([nm,v,b,d,round(dd(q.cost),2),round(dd(q.cost[~m]),2),int(m.sum())])
W=pd.read_pickle('g1.pkl')
for (s,ru,x,d),q in W.groupby(['src','rule','x','day']):
    if ru in 'CEG' and not q.exp.iloc[0]:continue
    n='random_points_sum' if s=='random' else s+'_copy';h=(lambda v:v.sum()) if s=='random' else dd
    R.append([ru,x,n,d,round(h(q.old),2),round(h(q.new),2),int(((q.new-q.old).abs()>.01).sum())])
R+=list(csv.reader(open('rules_c.csv')))
with open('rules.csv','w',newline='') as f:w=csv.writer(f);w.writerow('idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(','));w.writerows(R)
print(len(R),pd.DataFrame(R).groupby([0]).agg({1:'nunique',2:'nunique',3:'nunique'}))
