# per trade: a family's gain from an exit, less the gain random entries on the same day get from it (difference in level, since random entries have no own exit)
from ana_exits import *
for ds,L in(('30',Q.L30),('early',Q.E16)):
    X=pd.read_pickle(W+f'X{ds}.pkl'); R=pd.read_pickle(W+f'R{ds}.pkl'); r=R.groupby('day')[S].mean(); print(ds,'average per trade less the random-entry average of the same day (families 20+ trades)')
    t={}
    for q,x in X.groupby('fam'):
        if len(x)<20: continue
        t[q]={s:(x[s]-r[s].reindex(x.day).values).mean() for s in S}; t[q]['n']=len(x)
    t=pd.DataFrame(t).T; print(t.round(2).to_string()); print((t[S]>0).sum().to_string())
    v=(X[S]-r.reindex(X.day).values).groupby(X.day).mean(); print('all families, day mean above random and 90% range:',{s:(round(v[s].mean(),2),list(lohi(v[s].dropna().values))) for s in S})
    d=X.groupby('day')[['E3_25','E2_none','E1_60','own']].mean(); print(d.sort_values('E3_25').round(1).T.to_string())
