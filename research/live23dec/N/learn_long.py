"""Second and last search, same method, LONGER HOLDS (fixed before a result, 23 Dec night). 471 sessions, real option minute bars.
Candidates: at-the-money call and put every 5 minutes 09:45-14:30. Outcome: sold after HOLD minutes (60, then 150) or at 15:00, stop 30 % under the entry, no target, less 0.51 %.
Model: gradient boosting, settings fixed (depth 3, 200 rounds, rate 0.03, leaf 400), retrained each month on all earlier months, first 6
months never traded. A candidate is bought when its forecast is in the top 5 % of the training forecasts; one position at a time.
Second line: the same with shuffled outcomes (whole days exchanged) to show what the method finds in noise."""
import numpy as np,sys
HOLD=int(sys.argv[1])
from sklearn.ensemble import HistGradientBoostingRegressor as G
src=open("orb_grid.py",encoding="utf-8").read().split("RULES=")[0]; exec(src)
def arr6(rows):
    a=np.full((NB,6),np.nan)
    for ts,*v in rows:
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: a[m]=v
    return a
def ff6(a):
    a[~np.isfinite(a[:,4]),4]=0
    for m in range(1,NB):
        if not np.isfinite(a[m,3]): a[m,[0,1,2,3,5]]=a[m-1,[3,3,3,3,5]]
    return a
vix={}
for ts,c in con.execute("select ts,c from bars where kind='vix' and interval='1minute'"): vix.setdefault(ts[:10],{})[int(ts[11:13])*60+int(ts[14:16])-555]=c
import datetime as dt
X=[];Y=[];M=[];prev=None
for d in days:
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: prev=None; continue
    ff(sp); O={}
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c,v,oi from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[d],d+" 09:15",d+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((k,r),np.full((NB,6),np.nan))[m]=v
    O={k:ff6(a) for k,a in O.items() if np.isfinite(a[:,3]).sum()>200}
    c=sp[:,3]; lr=np.r_[0,np.diff(np.log(c))]; dte=(dt.date.fromisoformat(EXP[d])-dt.date.fromisoformat(d)).days; vx=vix.get(d,{})
    for m in range(30,286,5):
        k=float(round(c[m-1]/50)*50); a,b=O.get((k,'call')),O.get((k,'put'))
        if a is None or b is None or not np.isfinite(a[m-31,3]) or not np.isfinite(b[m-31,3]): continue
        n=m-1; hi,lo=sp[:m,1].max(),sp[:m,2].min(); st=a[n,3]+b[n,3]; tl=(max(dte,0)*375+375-m); iv=st/c[n]/np.sqrt(tl)*1.25; rv=lr[max(1,m-30):m].std(); rvd=lr[1:m].std()
        for s,o,q in ((1,a,b),(-1,b,a)):
            e=o[m,0]
            if not e>5: continue
            z=min(m+HOLD,346); L=o[m:z,2]<=e*.7; l=int(np.argmax(L)) if L.any() else 999
            y=(-30. if l<999 else 100*(o[z-1,3]/e-1))-.51; xt=m+l if l<999 else z-1
            r=lambda w:s*(c[n]-c[max(0,n-w)])/st; ch=lambda z,w:z[n,3]/z[max(0,n-w),3]-1
            f=[r(1),r(5),r(15),r(30),r(60),s*(c[n]-sp[0,0])/st,(s*(sp[0,0]-prev[0])/st if prev else np.nan),(s*prev[1]/st if prev else np.nan),(prev[2]/st if prev else np.nan),
               ((hi-c[n]) if s>0 else (c[n]-lo))/st,((c[n]-lo) if s>0 else (hi-c[n]))/st,(hi-lo)/st,st/c[n]*1e4,iv/1e-4,rv/iv,rvd/iv,ch(a,15)+ch(b,15),(a[n,3]+b[n,3])/(a[n-30,3]+b[n-30,3]),
               ch(o,5),ch(o,15),e/q[n,3],np.log1p(o[n-14:n+1,4].sum())-np.log1p(q[n-14:n+1,4].sum()),np.log1p(o[n-4:n+1,4].sum())-np.log1p(o[max(0,n-29):n+1,4].sum()/6),
               o[n,5]/max(o[n-30,5],1)-1 if o[n,5]>0 else np.nan,q[n,5]/max(q[n-30,5],1)-1 if q[n,5]>0 else np.nan,m,dte,vx.get(n,np.nan),(vx.get(n,np.nan)-vx.get(n-30,np.nan)),s]
            X.append(f);Y.append(y);M.append((d,m,xt))
    prev=(c[-1],c[-1]-sp[0,0],hi-lo)
X=np.array(X,float);Y=np.array(Y);D=np.array([x[0] for x in M]);T=np.array([x[1] for x in M]);XT=np.array([x[2] for x in M]); mon=np.array([x[:7] for x in D]); ms=sorted(set(mon)); rng=np.random.default_rng(11)
np.savez_compressed(f"learn_set_{HOLD}.npz",X=X,Y=Y,D=D,T=T,XT=XT); print("candidates",len(Y),"mean %.2f"%Y.mean())
def walk(y,tag):
    P=np.full(len(y),np.nan);tr=[]
    for q in ms[7:]:
        a=mon<q;b=np.flatnonzero(mon==q); g=G(max_depth=3,max_iter=200,learning_rate=.03,min_samples_leaf=400,l2_regularization=10,early_stopping=False,random_state=0).fit(X[a],y[a]); th=np.quantile(g.predict(X[a]),.95); P[b]=g.predict(X[b]); day=None
        for i in b[np.lexsort((-P[b],T[b],D[b]))]:
            if D[i]!=day: day,free=D[i],0
            if T[i]>free and P[i]>=th: tr.append(i); free=XT[i]
    tr=np.array(tr); ok=np.isfinite(P); ds=sorted(set(D[ok])); s=np.array([y[tr][D[tr]==d].sum() for d in ds]);n=np.array([(D[tr]==d).sum() for d in ds]); i=rng.integers(0,len(ds),(4000,len(ds))); z=s[i].sum(1)/np.maximum(n[i].sum(1),1)
    dec=np.argsort(np.argsort(P[ok]))*10//ok.sum()
    print(tag,"| judged days",len(ds),"trades",len(tr),"lost",(y[tr]<0).sum(),"| mean %+.2f (%+.2f to %+.2f)"%(y[tr].mean(),*np.percentile(z,[2.5,97.5])),"| losing days",sum((np.prod([1+v/100 for v in y[tr][D[tr]==d]])<1) for d in ds),"| mean by tenth of forecast",[round(float(y[ok][dec==j].mean()),2) for j in range(10)])
    return tr
tr=walk(Y,"real"); q=[x[:7] for x in D[tr]]; print("by month",{m:(q.count(m),round(float(Y[tr][np.array(q)==m].mean()),2)) for m in sorted(set(q))})
u=sorted(set(D)); 
for k in range(3):
    pm=dict(zip(u,rng.permutation(u))); idx={d:np.flatnonzero(D==d) for d in u}; ys=np.empty_like(Y)
    for d in u: z=Y[idx[pm[d]]]; ys[idx[d]]=np.resize(z,len(idx[d]))
    walk(ys,"shuffled %d"%k)
