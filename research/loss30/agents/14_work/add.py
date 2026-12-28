import pandas as pd,numpy as np
R=pd.read_pickle('two.pkl'); r=pd.read_csv('rules.csv'); r=r[~r.book.str.startswith('two years')]; f=lambda x:((1+x.sort_values('i').cost/100).prod()-1)*100; o=[]
for c in (1.,1.5,2.):
    for d,g in R.groupby('day'): k=g[~(g.z<-c)]; o.append(('8 falling knife back',f'z<-{c}','two years apex_edge alone',d,round(f(g),3),round(f(k),3) if len(k) else 0.,len(g)-len(k)))
r=pd.concat([r,pd.DataFrame(o,columns=r.columns)]); r.to_csv('rules.csv',index=False); print(len(r),r.setting.nunique(),r.groupby(['idea','setting','book']).ngroups)
T=pd.read_pickle('T2.pkl'); a=T[(T.book=='apex_edge')&(T.z<-1.5)]; print(a.cost[a.cost>0].sum(),a.cost[a.cost<=0].sum())
b=[('apex_edge',99,46,9,19,15,'Nifty kept going the way it was pulling back; 7 of 9 were stopped inside 9 minutes','No price check exists; dear buys lost no more than fair ones (+2.4 against +3.1 % a trade)','setup, freshness, strike, price 20 to 600, movement against decay (paper.py:605, 400, 864)','old falling-knife check back, shadow account only','46 days: 14 losers and 5 winners refused; two years: 235 and 122','KEEP; lead to count'),
('orb_right',51,23,5,7,17,'false break: Nifty turned within 5 to 25 points','a breakout always buys after a fast rise; skipping dear ones loses money over two years','setup, freshness, strike, price 20 to 600 (paper.py:701, 400)','none','-','KEEP under watch'),
('spot_orb45 (recorded)',47,16,4,7,11,'false break; 10 Dec was also the wrong range','same','same','right opening range, on from 28 Dec','already done','KEEP under watch')]
pd.DataFrame(b,columns='book,trades,lost,straight,gave_back,dear_lost,why_straight,why_dear,entry_check_today,best_change,effect,verdict'.split(',')).to_csv('books.csv',index=False)
