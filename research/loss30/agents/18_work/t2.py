import glob,numpy as np,pandas as pd,sys
W='D:/ApexOptions/research/loss30/agents/18_work/'; X=pd.concat([pd.read_pickle(f) for f in glob.glob(W+'y/*.pkl')]); D=sorted(X.day.unique()); half=D[len(D)//2]; r=np.random.default_rng(4)
odd={d:i%2 for i,d in enumerate(D)}; X['odd']=X.day.map(odd); print(len(D))
def rng(x,f,c):
    g=pd.DataFrame(dict(d=x.day.values,a=np.where(f,x[c],0),na=f.astype(int).values,b=np.where(f,0,x[c]),nb=(~f).astype(int).values)).groupby('d').sum().values; s=g[r.integers(0,len(g),(1000,len(g)))].sum(1); v=s[:,0]/np.maximum(1,s[:,1])-s[:,2]/np.maximum(1,s[:,3]); return np.percentile(v,[5,95]).round(2)
for nm,s in (('GRID',X.grid),('BREAKOUT',X.brk)):
    for e in (True,False):
        x=X[s&(X.exp==e)]; print('\n',nm,'EXPIRY' if e else 'other',len(x),x.day.nunique(),'H10 %.2f H30 %.2f'%(x.H10.mean(),x.H30.mean()))
        for m in 'run1 run5 avg10 ivjump lead local smile unexp'.split():
            y=x[x[m].notna()]; o=[]
            for q in (.95,.9,.8):
                f=y[m]>=y[m].quantile(q); o.append(f"top{round(100-100*q)}%: {y[f].H10.mean():+.2f}")
            f=y[m]>=y[m].quantile(.8); g=y[m]<=y[m].quantile(.2)
            h=[round(y[f&k].H10.mean()-y[~f&k].H10.mean(),2) for k in (y.odd==1,y.odd==0,y.day<half,y.day>=half)]
            print(f"{m:7s}",' '.join(o),'| top20 minus rest',rng(y,f,'H10'),'H30',rng(y,f,'H30'),'odd/even/half1/half2',h,f'| cheap20 {y[g].H10.mean():+.2f}',rng(y,g,'H10'))
