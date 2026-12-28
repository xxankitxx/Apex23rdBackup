import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B,numpy as np,pandas as pd,os
T=B.trades(); T['k']=T.apply(B.key,axis=1)
print(len(T),T.book.nunique()); print(T.dte.value_counts().sort_index())
T=T.drop_duplicates(['day','k','t_in','t_out']); print('distinct',len(T))
g=T.groupby('book').agg(n=('k','size'),d=('day','nunique')).sort_values('n',ascending=False); print(g.head(15)); print(g.loc[[b for b in('apex_edge','spot_orb45','c20_9y','noise_brk','spot_brk','random_entry') if b in g.index]])
tot=[];
for day in B.days():
    D=B.day(day); t=T[T.day==day]; s=D.spot; op=~np.isnan(D.bid)&(D.age<15)
    line=[]
    for r in t.itertuples():
        i=D.sec(r.t_in); j=D.sec(r.t_out); sg=1 if r.rr=='CE' else -1
        for m in(-2,-1,1,2):   # + = deeper itm
            q=D.ix.get(f"NIFTY|OPT|{r.expiry}|{int(r.strike-50*sg*m)}|{r.rr}")
            tot.append((day,r.book,m,q is not None and i<B.N and op[q,i] and j<B.N and op[q,j]))
    print(day,len(D.keys),sorted({(k.split('|')[2]) for k in D.keys if 'OPT' in k}))
x=pd.DataFrame(tot,columns='day book m ok'.split()); print(x.groupby('m').ok.mean()); p=x[x.book.isin(['apex_edge','spot_orb45'])]; print(p.groupby(['book','m']).ok.agg(['mean','size']))
