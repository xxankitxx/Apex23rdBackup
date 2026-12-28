import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, pandas as pd, re
d=pd.read_csv(B.H+'trades.csv',low_memory=False)
print(len(d),d.day.min(),d.day.max(),d.book.nunique())
d['rk']=d.reason.astype(str).str.replace('COUNCIL ','C:').str.split(r'[ (]').str[0]
print(d.groupby('rk').agg(n=('ret','size'),ret=('ret','mean'),books=('book','nunique')).sort_values('n',ascending=False).to_string())
r=d[d.day>='2026-12-15']
g=d.groupby('book').agg(n=('ret','size'),d0=('day','min'),d1=('day','max'),ret=('ret','mean'))
g['why']=[', '.join(f'{k}:{v}' for k,v in d[d.book==b].rk.value_counts().head(7).items()) for b in g.index]
pd.set_option('display.width',260,'display.max_colwidth',150); print(g.to_string())
