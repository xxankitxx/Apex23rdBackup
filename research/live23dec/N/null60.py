"""Fixed before running: is the 60-minute hold's forecast better than chance? Two measures on the 341 judged days:
(1) rank correlation of forecast with outcome over all candidates, (2) mean of the trades taken (as learn_long.py).
Null: 20 sets with whole days' outcomes exchanged. Call it a lead only if the real set beats at least 19 of 20 on BOTH."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor as G
z=np.load("learn_set_60.npz"); X,Y,D,T,XT=(z[k] for k in ("X","Y","D","T","XT")); mon=np.array([d[:7] for d in D]); ms=sorted(set(mon)); u=sorted(set(D)); idx={d:np.flatnonzero(D==d) for d in u}
rk=lambda a:np.argsort(np.argsort(a))
def walk(y):
    P=np.full(len(y),np.nan);tr=[]
    for q in ms[7:]:
        a=mon<q;b=np.flatnonzero(mon==q); g=G(max_depth=3,max_iter=200,learning_rate=.03,min_samples_leaf=400,l2_regularization=10,early_stopping=False,random_state=0).fit(X[a],y[a]); th=np.quantile(g.predict(X[a]),.95); P[b]=g.predict(X[b]); day=None
        for i in b[np.lexsort((-P[b],T[b],D[b]))]:
            if D[i]!=day: day,free=D[i],0
            if T[i]>free and P[i]>=th: tr.append(i); free=XT[i]
    ok=np.isfinite(P); return np.corrcoef(rk(P[ok]),rk(y[ok]))[0,1],y[tr].mean(),len(tr)
r=walk(Y); print("real: rank corr %.4f, mean %+.2f, trades %d"%r,flush=True); rng=np.random.default_rng(77); N=[]
for k in range(20):
    pm=rng.permutation(u); ys=np.empty_like(Y)
    for d,e in zip(u,pm): ys[idx[d]]=np.resize(Y[idx[e]],len(idx[d]))
    N.append(walk(ys)); print("shuffled %d: %.4f %+.2f %d"%(k,*N[-1]),flush=True)
print("real beats shuffled on correlation %d of 20, on mean %d of 20"%(sum(r[0]>n[0] for n in N),sum(r[1]>n[1] for n in N)))
