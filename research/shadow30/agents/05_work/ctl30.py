"""Do room and not-at-high refuse worse trades? On the books' own trades and, as control, on random_entry's trades of the same 30 days."""
from lib import *
T=pd.concat([Q.t30(),Q.early()]); T=T[T.book=='random_entry'].assign(k=lambda x:x.t_in); T['set']='random_entry'
G=g[g.book.isin(['t28_gap'])].assign(set=lambda x:'t28_gap '+x.exp.map({True:'expiry',False:'normal'}))
g['pri']=(g.book!='t28_gap').astype(int); a=g[g.exp].sort_values(['pri','trigger_t']); a=a.assign(b=(a.trigger_t//3)).drop_duplicates(['day','rr','b']).assign(set='all family retests')
A=pd.concat([x[['set','day','rr','strike','expiry','k','cost']] for x in(T,G,a)]); o=[]
for day,z in A.groupby('day'):
    M=Day2(day); D=M.D
    for r in z.itertuples():
        i=D.sec(r.k)-1; k=D.ix.get(B.key(r))
        if k is None or i<1300: continue
        x=M.gr(k,int(r.strike),r.rr,i)
        if x and r.expiry==M.exp: o.append((r.set,day,r.cost,*[M.room(x,i,q) for q in(.75,1.,1.25)],*[M.high(k,i,q) for q in(1.,2.,4.)]))
o=pd.DataFrame(o,columns='set day cost room.75 room1 room1.25 high1 high2 high4'.split()); o.to_csv('ctl30.csv',index=False); rng=np.random.default_rng(4)
for s,z in o.groupby('set'):
  for l,y in(('L30',z[z.day.isin(Q.L30)]),('early',z[~z.day.isin(Q.L30)])):
    for c in o.columns[3:]:
        m=y[c].astype(bool); k=m.sum()
        if 0<k<len(y): v=y.cost.values; u=np.array([v[rng.permutation(len(v))[:k]].mean() for _ in range(2000)]); print(f"{s:20} {l:5} {c:8} refused {k}/{len(y)} won {(y.cost[m]>0).sum()} avg {y.cost[m].mean():+.2f} kept {y.cost[~m].mean():+.2f} | random as good {(u<=y.cost[m].mean()).mean():.2f} | days {y.day[m].nunique()}")
