import sys;sys.path.insert(0,'D:/ApexOptions/research/books25dec');import bench as B,re
T=B.trades();T['rk']=T.reason.astype(str).str.replace(r'[-+]?\d[\d.,:]*','#',regex=True).str.slice(0,60)
T['stopish']=T.reason.astype(str).str.contains('STOP|CUT|LOSS|hard',case=False)
g=T.groupby('rk').agg(n=('net','size'),books=('book','nunique'),net=('net','mean'),mn=('net','min')).sort_values('n',ascending=False);print(g.head(70).to_string())
b=T.groupby('book').agg(n=('net','size'),days=('day','nunique'),net=('net','mean'),below12=('net',lambda x:(x<-12).sum()),mn=('net','min'),s12=('net',lambda x:x[x<-12].sum())).sort_values('below12',ascending=False);print(len(b));print(b.round(2).to_string())
