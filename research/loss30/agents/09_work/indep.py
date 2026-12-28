"""PANIC on trades of ALL OTHER books (not my eight), distinct trades, both periods: does an unexplained rise in the last 60 s before the buy cost money?"""
import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np
B=L.B; F=L.facts(); my='sq_expand rev_fbreak ch_break adv_expand itm_vw ec_noise_brk noise_brk summit_turn'.split()
X=F[~F.book.isin(my)].drop_duplicates('trade').reset_index(drop=True); X=X.dropna(subset=['strike','ask','cost']); o=np.full(len(X),np.nan); X=X.reset_index(drop=True)
for d,g in X.groupby('day'):
    D=B.day(d); sp=pd.Series(D.spot).ffill().values; C={}
    for n,r in zip(g.index,g.itertuples()):
        k=D.ix.get(f"NIFTY|OPT|{r.expiry}|{int(r.strike)}|{r.rr}")
        if k is None: continue
        if k not in C: C[k]=(pd.Series(D.ask[k]).ffill().values+pd.Series(D.bid[k]).ffill().values)/2
        m=C[k]; i=D.sec(r.t_in); 
        if i<960: continue
        sg=1 if r.rr=='CE' else -1; dl=abs(r.delta) if r.delta==r.delta else .52; o[n]=(m[i]-m[i-60]-dl*sg*(sp[i]-sp[i-60]))/m[i-60]*100
X['x']=o; X=X[X.x.notna()]; X['exp']=X.day==X.expiry; print(len(X))
def ci(v,d):
    g=pd.DataFrame(dict(v=v,d=d)).groupby('d').v.agg(['sum','size']).values; r=np.random.default_rng(1); q=g[r.integers(0,len(g),(2000,len(g)))].sum(1); q=q[:,0]/q[:,1]; return f"({np.percentile(q,5):+.2f},{np.percentile(q,95):+.2f})"
for per in ('last30','early16'):
    for nm,s in (('all',X[X.period==per]),('normal',X[(X.period==per)&~X.exp]),('expiry',X[(X.period==per)&X.exp])):
        print(per,nm,len(s),end=' : ')
        for a,b in ((-99,-1),(-1,0),(0,1),(1,2),(2,3),(3,99)):
            q=s[(s.x>a)&(s.x<=b)]; print(f"[{a},{b}] {len(q)} {q.cost.mean():+.2f} {ci(q.cost.values,q.day.values)} lost {(q.cost<=0).mean()*100:.0f}%",end=' | ')
        print()
