import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, pandas as pd, numpy as np
pd.set_option('display.width',220,'display.max_rows',400,'display.max_columns',40)
d=pd.read_csv(B.H+'trades.csv',low_memory=False); T=B.trades()
print(len(d),len(T),d.book.nunique(),d.day.nunique(),T.day.nunique(), len(T.drop_duplicates(['day','rr','strike','t_in','t_out'])))
g=T.groupby('book').agg(n=('net','size'),days=('day','nunique'),gross=('ret','mean'),real=('real_net','mean'),first=('day','min'),last=('day','max'))
g['perday']=g.n/g.days; print(g.sort_values('n',ascending=False).round(2).to_string())
