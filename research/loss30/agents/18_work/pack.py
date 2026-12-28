from a import *
import glob
P=[pd.read_csv(W+f) for f in ('rules.csv','rules_two_years.csv','rules_more.csv')]; P[1]['setting']+=' (rows = sum of trades)'; rows=[]
R=pd.read_pickle(W+'late.pkl'); R=R[R.kind=='book']
for th in (.25,.5,1.):
    for s in (0,1,2,5):
        for e in (True,False):
            x=R[(R.gap>=th)&(R.exp==e)&R[f'n{s}'].notna()].groupby('day').agg(o=(f'j{s}','mean'),n=(f'n{s}','mean'),c=('trade','size')); rows+=[(f'8 cheaper neighbour, both bought {s} s later (mean of changed trades)',f'{th}% '+('expiry' if e else 'other'),'ALL',d,round(t.o,3),round(t.n,3),int(t.c)) for d,t in x.iterrows()]
            if s: x=R[(R.gap>=th)&(R.exp==e)&R[f'j{s}'].notna()].groupby('day').agg(o=('j0','mean'),n=(f'j{s}','mean'),c=('trade','size')); rows+=[(f'11 out of line against a neighbour: buy {s} s later (mean of changed trades)',f'{th}% '+('expiry' if e else 'other'),'ALL',d,round(t.o,3),round(t.n,3),int(t.c)) for d,t in x.iterrows()]
Y=pd.concat([pd.read_pickle(f) for f in glob.glob(W+'y/?.pkl')])
for nm,s in (('two years, any time',Y.grid),('two years, plain 12-minute break',Y.brk)):
    for e in (True,False):
        x=Y[s&(Y.exp==e)]
        for m in 'run1 run5 avg10 ivjump lead local smile unexp'.split():
            y=x[x[m].notna()]
            for q in (.95,.9,.8):
                f=y[m]>=y[m].quantile(q); g=y.assign(n=np.where(f,0,y.H10),f=f).groupby('day').agg(o=('H10','mean'),n=('n','mean'),c=('f','sum')); g=g[g.c>0]; rows+=[(f'refuse dear {m} ({nm}, 10-minute hold, day mean)',f'top{100-100*q:.0f}% '+('expiry' if e else 'other'),'market',d,round(t.o,2),round(t.n,2),int(t.c)) for d,t in g.iterrows()]
Z=pd.concat(P+[pd.DataFrame(rows,columns=P[0].columns)]); Z.to_csv(W+'rules.csv',index=False); print(len(Z),Z.groupby(['idea','setting','book']).ngroups)
k=R[(R.exp==False)&(R.gap>=.5)&R.day.isin(L.L30)&R.n1.notna()]; print('neighbour at 1 s: days better',((k.n1-k.j1).groupby(k.day).mean()>0).sum())
