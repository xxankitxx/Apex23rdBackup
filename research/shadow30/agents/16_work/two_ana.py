import pandas as pd,numpy as np
Y=pd.read_pickle('Y2.pkl'); r=np.random.default_rng(1); S=['E1_10','E1_30','E1_60','E2_20','E2_40','E2_none','E3_8','E3_15','E3_25','M']; days=sorted(Y.day.unique())
def rg(x,c):
    s=x.groupby('day')[c].agg(['sum','count']).values; i=r.integers(0,len(s),(1500,len(s))); q=s[i,0].sum(1)/s[i,1].sum(1); return np.percentile(q,[5,95]).round(2)
print(len(days),'sessions; average % per trade after 0.51 % cost, 90% range over days')
for e,x in Y.groupby('ent'):
    print(e,'trades',len(x),'false alarm share',round(1-x.good.mean(),2)); print('   ',' | '.join(f"{s} {x[s].mean():+.2f} {list(rg(x,s))}" for s in S))
print('difference from random entries, by half of the two years'); h=days[len(days)//2]; R=Y[Y.ent=='random']
for e in Y.ent.unique():
    if e!='random':
        x=Y[Y.ent==e]; print(e,{s:(round(x[s][x.day<h].mean()-R[s][R.day<h].mean(),2),round(x[s][x.day>=h].mean()-R[s][R.day>=h].mean(),2)) for s in S})
print('M1 before 09:40 / later'); 
for e in [q for q in Y.ent.unique() if q[:2]=='M1']: x=Y[Y.ent==e]; a,b=x[x.m<25],x[x.m>=25]; print(e,len(a),round(a.M.mean(),2),round(a.E1_30.mean(),2),rg(a,'E1_30'),'|',len(b),round(b.M.mean(),2),round(b.E1_30.mean(),2),rg(b,'E1_30'), 'lost',(x.M<=0).sum(),'days',x.day.nunique())
print('D1 on stand-in entries: fact yes / no, bracket E2_20 and hold E1_30')
for e in('dc12','orb30','random'):
    x=Y[Y.ent==e]; q={'a_wide (after 09:45)':(x[x.m>=30],'big'),'b_side1030 (after 10:30)':(x[x.m>=76],'with1030'),'c_expiry':(x,'exp')}
    for n,(y,c) in q.items():
        f=y[c].astype(bool); print(e,n,' '.join(f"{s}: {y[s][f].mean():+.2f} {list(rg(y[f],s))} / {y[s][~f].mean():+.2f}" for s in('E2_20','E1_30')),f.sum(),(~f).sum())
