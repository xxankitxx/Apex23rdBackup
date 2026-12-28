import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np, csv
X=pd.read_pickle('X.pkl'); X3=X[X.period=='last30']; U=X3.drop_duplicates('trade')
hr=U.minute
for n,m in {'up 40 % or more in 5 min':U.prem300>=40,'up 12 % in 30 s':U.burst>=12,'paid 2 % over signal':U.cap>=2,'wobble >= 5 %':U.noise>=5,'expiry after 13:30':(U.dte==0)&(hr>=255),'three or more dear marks':U.dear_n>=3,'five dear':U.dear_n>=5,'falling 1 % in 5 s':U.tick<=-1,'calls':U.rr=='CE'}.items():
    a,b=U[m],U[~m]; print(n,len(a),'days',a.day.nunique(),'lost',(a.cost<=0).sum(),'won',(a.cost>0).sum(),'avg %.2f others %.2f'%(a.cost.mean(),b.cost.mean()),'big wins >8:',int((a.cost>8).sum()),'big losses <-8:',int((a.cost<-8).sum()))
print('all big',int((U.cost>8).sum()),int((U.cost<-8).sum())); print('worst 27 on expiry',(U[U.cost<=-10].dte==0).sum(),len(U[U.cost<=-10]))
# extra settings of idea 3 on the pooled forecast books, for the record
W=pd.read_csv('rules.csv'); Y=X[X.book.isin(['p02_clock','p02_top1','p05_adaptive'])&(X.period=='last30')].drop_duplicates('trade'); g=lambda q:q.sort_values('t_in').groupby('day').cost.apply(lambda v:((1+v/100).prod()-1)*100).reindex(L.L30).fillna(0)
a=g(Y); rows=[]
for n in(4,5,6,7,8):
    b=g(Y[Y.burst>=n]); rows+=[('3 BURST pooled forecast books',n,'p02_clock+p02_top1+p05_adaptive',d,round(a[d],2),round(b[d],2),int(((Y.day==d)&~(Y.burst>=n)).sum())) for d in L.L30]
W=W[~W.idea.str.contains('pooled')]; pd.concat([W,pd.DataFrame(rows,columns=W.columns)]).to_csv('rules.csv',index=False)
T={'s03_recruit':('Sold when the breadth reading flips, half of them within 23 s','Flip while the option is near its 5-min high; nothing checks price','STOP'),'p05_adaptive':('Forecast changed its mind within seconds (table fault, fixed 24 Dec) or -5 % stop hit','Bought up to 12 % over the signal price on expiry day','KEEP (judge from 28 Dec)'),'p02_clock':('-5 % stop inside the option\'s own wobble; forecast has no direction','Expiry-day calls after a 30 to 180 % rise','STOP'),'p02_ctl_mom':('-5 % stop after a 14-point futures burst that turned at once','Buys the burst itself, so half its buys are dear by design','KEEP (comparison)'),'p02_top1':('-5 % stop in 20 s; the surest forecasts are no better','Same as p02_clock','KEEP (test of the forecast)'),'s01_transmit':('Gap reversed or 10-point stop; signal equals random','Same expiry-day bursts','STOP'),'s01_ctl_sfut':('10-point stop straight after the burst','Buys the burst itself','STOP'),'s01_ctl_cash':('10-point stop straight after the burst','Buys the burst itself; its dear buys did better than the others','KEEP')}
with open('books.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow('book,trades,lost,straight,gave_back,dear_lost,why_straight,why_dear,entry_check_today,best_change,effect,verdict'.split(','))
    for b,(s,d,v) in T.items():
        x=X3[X3.book==b]; w.writerow([b,len(x),(x.cost<=0).sum(),(x.how=='STRAIGHT').sum(),x.how.isin(['UP_5','UP_10']).sum(),(x.dear&(x.cost<=0)).sum(),s,d,'none on price: buys the next print within 3 s (10 s if the engine was slow) at any price','none held','0 of 192 settings passed',v])
        print(b,'best30s straight sec med',(x[x.how=='STRAIGHT'].hold_min*60).median(),'calls',round((x.rr=='CE').mean(),2),'lost days',(x.sort_values('t_in').groupby('day').cost.apply(lambda v:(1+v/100).prod())<=1).sum(),x.day.nunique())
