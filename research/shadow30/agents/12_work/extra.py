"""7b: strongest 1 in 20 of the 60-s turn (and the 30-s fade), held 5/15/30 min, all rebuilt signals, 46 days; random entries beside it. appends to rules.csv"""
from lib import *
import rules as U
P=[]
for d in Q.DAYS:
    L=lab(d)
    for b in('n01_ctl_price_ind','n02_ctl_mr'):
        C=U.cands(L,b,'rebuilt'); C=C[C.st>=U.thr(b,d,.05)] if len(C) else C
        for m in(5,15,30):
            for t in U.run(L,C,U.hold(m)): P.append(dict(t,book=b,set=m,rnd=0))
            for c in(1,2,3):
                if len(C):
                    for t in U.run(L,U.rnd(L,C),U.hold(m)): P.append(dict(t,book=b,set=m,rnd=c))
P=pd.DataFrame(P); rows=[]
for (b,m),g in P.groupby(['book','set']):
    for nm,ds in(('30 sessions',Q.L30),('early 16',Q.E16)):
        x=g[(g.rnd==0)&g.day.isin(ds)]; y=daily(x).reindex(ds).fillna(0); r=g[(g.rnd>0)&g.day.isin(ds)]; k=np.random.default_rng(1).integers(0,len(ds),(2000,len(ds)))
        print(b,m,nm,'trades',len(x),'days',x.day.nunique(),'avg',round(x.cost.mean(),2),'random',round(r.cost.mean(),2),'day',round(y.mean(),2),np.percentile(y.values[k].mean(1),[5,95]).round(2),'odd',round(y[::2].mean(),2),'even',round(y[1::2].mean(),2),'without best day',round((y.sum()-y.max())/(len(y)-1),2),'up days',int((y>0).sum()),'without best 2 trades',round((x.cost.sum()-x.cost.nlargest(2).sum())/max(1,len(x)-2),2))
        if nm[0]=='3':
            n=x.groupby('day').size(); rows+=[('7b strongest 1 in 20, held (seen first)',m,'NEW_'+b,d,0,round(y[d],3),int(n.get(d,0))) for d in ds]
z=pd.read_csv(W+'rules.csv'); z=z[~z.idea.str.startswith('7b')]; pd.concat([z,pd.DataFrame(rows,columns=z.columns)]).to_csv(W+'rules.csv',index=False); P.to_pickle(W+'data/extra.pkl')
