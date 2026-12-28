import sys,re,glob; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np, pandas as pd
W='D:/ApexOptions/research/loss30/agents/18_work/'; M=['run60','avg10','slip','spread','ivjump','lead','local','smile','unexp']
FAM={}; NAM={}
for l in open('D:/ApexOptions/research/shadow30/ASSIGN.md'):
    m=re.match(r'(\d\d)\. (.*?) \(\d+\): (.*)',l)
    if m and int(m[1])<14:
        NAM[int(m[1])]=m[2]
        for b in m[3].split(): FAM[b]=int(m[1])
def load():
    X=pd.concat([pd.read_pickle(f) for f in sorted(glob.glob(W+'m/*.pkl'))],ignore_index=True)
    F=L.facts(); F=F[['trade','day','book','period','dte','slip_pct','how','t_in']].copy(); F['fam']=F.book.map(FAM); F['slip']=F.slip_pct
    u=F.drop_duplicates('trade')[['trade','period','dte','slip','how']]; X=X.merge(u,on='trade'); X['exp']=X.dte==0; X.loc[X.kind=='random','slip']=np.nan
    i=X.i; h=lambda a,b:(a*60+b-540)*60
    bad=((X.day=='2026-11-13')&i.between(h(11,30),h(12,23)))|((X.day=='2026-12-24')&(i.between(h(12,33),h(12,50))|i.between(h(14,48),h(14,51))))
    X=X[~bad&(X.spread<5)]; return X,F
def cuts(X,q):
    u=X[(X.kind=='book')&(X.period=='last30')]; return {(m,e):u[u.exp==e][m].quantile(q) for m in M for e in (True,False)}
def flag(X,m,C): return X[m]>=np.where(X.exp,C[m,True],C[m,False])
rg=np.random.default_rng(3)
def diff(x,f,n=1000):
    """mean refused, mean kept, 90 % day-resampled range of refused mean and of (refused-kept)"""
    g=pd.DataFrame(dict(d=x.day.values,a=np.where(f,x.cost,0),na=f.astype(int),b=np.where(f,0,x.cost),nb=(~f).astype(int))).groupby('d').sum().values
    if g[:,1].sum()==0: return None
    s=g[rg.integers(0,len(g),(n,len(g)))].sum(1); a=s[:,0]/np.maximum(s[:,1],1); b=s[:,2]/np.maximum(s[:,3],1); t=g.sum(0)
    return t[0]/t[1],t[2]/max(1,t[3]),np.percentile(a,[5,95]),np.percentile(a-b,[5,95])
