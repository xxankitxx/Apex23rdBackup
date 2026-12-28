import glob,numpy as np,pandas as pd
W='D:/ApexOptions/research/loss30/agents/16_work/'; X=pd.concat([pd.read_pickle(f) for f in glob.glob(W+'y2_?.pkl')]).reset_index(drop=True); rng=np.random.default_rng(1); ds=sorted(X.day.unique()); half=ds[len(ds)//2]; X['p']=np.where(X.day<half,'A','B')
print(len(ds),'days'); X['st']=(X.c<=0)&(X.pk<1.25)
print(X.groupby(['who','exp']).agg(n=('c','size'),lost=('c',lambda v:(v<=0).mean()),straight=('st','mean'),avg=('c','mean')).round(3))
rows=[];daily=[]
def rep(nm,st,g,c,new,op,who):
    dz=new-g.c; z=dz-dz.where(op).groupby(g.day).transform('mean'); q=pd.DataFrame(dict(d=g.day[c],x=z[c])).groupby('d').x.agg(['sum','size']).values; i=rng.integers(0,len(q),(2000,len(q))); m=q[i,0].sum(1)/q[i,1].sum(1)
    rows.append(dict(idea=nm,setting=st,who=who,n=len(g),changed=int(c.sum()),gain=dz[c].mean(),over_random=z[c].mean(),lo=np.percentile(m,2.5),hi=np.percentile(m,97.5),A=z[c&(g.p=='A')].mean(),B=z[c&(g.p=='B')].mean(),winners_lost=int(((g.c>0)&c&(new<=0)).sum()),better=int((dz[c]>0).sum()),old=g.c.mean(),new=g.c.where(~c,new).mean()))
for who,g0 in X.groupby('who'):
    for ex,g in ((('oth'),g0[~g0.exp]),('exp',g0[g0.exp])):
        w=who+' '+ex
        for x in (2,4,6): c=(g.t>1)&(g.r1<=-x); rep('3 cut 60 s if down',x,g,c,g.x1,g.t>1,w)
        for q in (1,2,3): c=(g.t>q)&(g[f'k{q}']<1.25); rep('4 cut never +1%',q,g,c,g[f'x{q}'],g.t>q,w)
        for x in (4,8,12): c=(g.t>1)&(g.n1<=-x); rep('5 cut Nifty against',x,g,c,g.x1,g.t>1,w)
        for x in (.5,1,2): k=g.r1>=x; rows.append(dict(idea='2 confirm after 1 min',setting=x,who=w,n=len(g),changed=int(k.sum()),old=g.c.mean(),new=g.cf[k].mean(),gain=g.cf[k].mean()-g.cf.mean(),A=g.cf[k&(g.p=='A')].mean(),B=g.cf[k&(g.p=='B')].mean()))
T=pd.DataFrame(rows).round(2); T.to_csv(W+'tests_2y.csv',index=False); print(T.to_string(index=False))
