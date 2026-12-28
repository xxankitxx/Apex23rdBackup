import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q,pandas as pd,numpy as np
d=pd.read_pickle('D:/ApexOptions/research/shadow30/agents/19_work/all.pkl'); T=Q.t30(); R={b:Q.daily(g).reindex(Q.L30).fillna(0) for b,g in T.groupby('book')}
rows=[]
for (a,b),g in d.groupby(['ag','book']):
    if b not in R: continue
    for (i,s),h in g.groupby(['idea','setting']): o=h.set_index('day').old_day_pct.reindex(Q.L30); rows.append((a,b,round(o.mean(),2),round(R[b].mean(),2),round((o-R[b]).abs().mean(),1)))
x=pd.DataFrame(rows,columns='ag book used real absdiff'.split()).drop_duplicates(); print(x[x.absdiff>.3].to_string())
