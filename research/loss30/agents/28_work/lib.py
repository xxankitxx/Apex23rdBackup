import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,numpy as np,pandas as pd,glob
W='D:/ApexOptions/research/loss30/agents/28_work/'; rng=np.random.default_rng(28)
def load():
    X=pd.concat([pd.read_pickle(W+f'f{p}.pkl') for p in range(4)]).reset_index(drop=True)
    for c in ('zt','zf','r15t','sig15'): X[c]=pd.to_numeric(X[c],errors='coerce')
    X['z']=X.zt.fillna(X.zf); X['exp']=X.dte==0; return X
def dday(T,days,c='cost'):   # all-in compounded day result, days without a trade 0
    v=np.log1p(np.maximum(T[c].to_numpy(float),-99)/100); i=pd.Index(days).get_indexer(T.day); ok=i>=0; return (np.expm1(np.bincount(i[ok],v[ok],len(days)))*100)
def ci(z,n=4000): r=np.random.default_rng(3); m=z[r.integers(0,len(z),(n,len(z)))].mean(1); return round(np.percentile(m,5),2),round(np.percentile(m,95),2)
def gap(T,m,c='cost',n=3000):
    ds=sorted(T.day.unique()); i=pd.Index(ds).get_indexer(T.day); v=T[c].to_numpy(float); k=len(ds)
    A=np.stack([np.bincount(i[m],v[m],k),np.bincount(i[m],minlength=k),np.bincount(i[~m],v[~m],k),np.bincount(i[~m],minlength=k)]); r=np.random.default_rng(4).integers(0,k,(n,k)); q=A[:,r].sum(2); d=q[0]/np.maximum(q[1],1)-q[2]/np.maximum(q[3],1); return round(np.percentile(d,5),1),round(np.percentile(d,95),1)
def judge(T,m,days,c='cost',luck=1000,pool=None):
    """refuse T[m]. pool = trades from which random refusals are drawn (default all)"""
    m=np.asarray(m,bool); n=int(m.sum())
    if n==0: return dict(ref=0)
    x=T[c][m]; a=dday(T,days,c); b=dday(T[~m],days,c); z=b-a; r=np.random.default_rng(5)
    v=np.log1p(T[c].to_numpy(float)/100); i=pd.Index(days).get_indexer(T.day); base=np.bincount(i,v,len(days)); pos=np.flatnonzero(np.ones(len(T),bool) if pool is None else np.asarray(pool)); W_=[]
    for _ in range(luck):
        q=r.choice(pos,n,replace=False); W_.append(np.expm1(base-np.bincount(i[q],v[q],len(days))).mean()*100)
    return dict(ref=n,days=T.day[m].nunique(),lost=int((x<=0).sum()),won=int((x>0).sum()),ref_avg=round(x.mean(),2),kept_avg=round(T[c][~m].mean(),2),gap90=gap(T,m,c),day=round(z.mean(),2),odd=round(z[::2].mean(),2),even=round(z[1::2].mean(),2),nobest=round((z.sum()-z.max())/(len(z)-1),2),losedays=f"{int((a<0).sum())}>{int((b<0).sum())}",luck=round(100*np.mean(np.array(W_)>=b.mean()),1))
def pr(n,d): print(f"{n:42}",' '.join(f"{k}={v}" for k,v in d.items()))
