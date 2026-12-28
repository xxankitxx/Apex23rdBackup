import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench30 as Q, bench as B, pandas as pd
R=pd.read_csv('raw.csv',low_memory=False)
import numpy as np
T=pd.concat([Q.t30(),Q.early()]); T=T[T.book.isin(R.book.unique())][['day','book','t_in','cost','net','ret','peak_bid','low_bid','hold_min','spread_pct','max_age','t_peak','dte']]
R['k']=R.t_in.round(2); T['k']=T.t_in.round(2)
X=R.drop(columns=['t_in']).merge(T,on=['day','book','k'],how='left'); print(len(R),len(X),X.cost.isna().sum())
X['l30']=X.day.isin(Q.L30); X['exp']=X.ep_type.eq('SPOT-RETEST'); X.to_csv('x.csv',index=False)
