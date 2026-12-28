"""Part 1c, 1d: overlap, thrown-out cases, placebo, other fitting windows, inside distance bands, segments."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,math,collections
src=open("a1_repro.py",encoding="utf-8").read()
import csv
D="D:/ApexOptions/docs/"
def read(p):
    with open(p,encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
exec(src[src.index("f=lambda r,k"):src.index('U=[r for r')]); exec(src[src.index("def fit(X,y"):src.index('G=["sup"')])
def rng_(v,seed=17,n=10000): v=np.asarray(v,float); q=np.random.default_rng(seed).choice(v,(n,len(v)),replace=True).mean(1); return np.quantile(q,[.025,.975]).round(5)
R=read(D+"195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv"); G=["sup","logd","dcap","exp","put"]
U=[r for r in R if r["outcome"]!="censored"]; F=[feats(r) for r in U]; ALL=list(F[0]); X=np.array([[r[k] for k in ALL] for r in F]); gi=[ALL.index(k) for k in G]
Y=np.array([r["outcome"]!="untouched" for r in U],float); S=np.array([r["session"] for r in U]); T=np.array([float(r["level_epoch"]) for r in U]); tr=S<"2026-12-01"; te=~tr
B=lambda p,y: float(np.mean((p-y)**2))
def days_better(a,b,s):   # a benchmark loss, b model loss
    d=np.array([(a-b)[s==x].mean() for x in sorted(set(s))]); return d
pg,pa=fit(X[tr][:,gi],Y[tr])(X[te][:,gi]),fit(X[tr],Y[tr])(X[te]); lg,la=(pg-Y[te])**2,(pa-Y[te])**2; st,tt,yt=S[te],T[te],Y[te]
# thrown out although the touch was seen
C=[r for r in R if r["outcome"]=="censored" and r["contact_s"]!=""]; XC=np.array([[feats(r)[k] for k in ALL] for r in C]); sC=np.array([r["session"] for r in C]); m=sC>="2026-12-01"
Xt=np.r_[X[tr],XC[~m]]; yt2=np.r_[Y[tr],np.ones((~m).sum())]; Xe=np.r_[X[te],XC[m]]; ye=np.r_[yt,np.ones(m.sum())]
print("with the %d seen touches put back: benchmark %.6f, all 17 %.6f"%(len(C),B(fit(Xt[:,gi],yt2)(Xe[:,gi]),ye),B(fit(Xt,yt2)(Xe),ye)))
# overlap
def thin(s,t,w,seed):
    r=np.random.default_rng(seed); keep=[]
    for d in sorted(set(s)):
        i=np.flatnonzero(s==d); i=i[np.lexsort((r.random(len(i)),t[i].astype(int)))]; last=-1e18
        for j in i:
            if t[j]-last>=w: keep.append(j); last=t[j]
    return np.array(keep)
for nm,s,t in (("fit",S[tr],T[tr]),("December",st,tt)):
    print(nm,"cases",len(s),"| different purchase seconds",len(set(zip(s,t.astype(int)))),"| different contracts-moments",len(set((r["session"],r["key"],r["level_epoch"]) for r,q in zip(U,tr if nm=="fit" else te) if q)),"| windows of 90 s that do not overlap",len(thin(s,t,90,0)))
res=[]
for k in range(40):
    i=thin(st,tt,90,k); d=days_better(lg[i],la[i],st[i]); res.append((B(pg[i],yt[i]),B(pa[i],yt[i]),d.mean(),(d>0).sum(),len(i)))
res=np.array(res); print("one case a window, 40 draws: cases %d, benchmark %.4f, all 17 %.4f, gain %.5f (lowest draw %.5f), days better: middle %d, lowest %d"%(res[:,4].mean(),*res[:,:3].mean(0),res[:,2].min(),np.median(res[:,3]),res[:,3].min()))
i=thin(st,tt,90,0); print("range of the gain on one such draw",rng_(days_better(lg[i],la[i],st[i])))
# both fit and judge thinned
ti=thin(S[tr],T[tr],90,1); p1,p2=fit(X[tr][ti][:,gi],Y[tr][ti])(X[te][:,gi]),fit(X[tr][ti],Y[tr][ti])(X[te]); d=days_better((p1-yt)**2,(p2-yt)**2,st); print("fitted on %d separate windows: benchmark %.6f, all 17 %.6f, days better %d"%(len(ti),B(p1,yt),B(p2,yt),(d>0).sum()))
# placebo: the 12 added readings handed to the wrong case of the same day
r=np.random.default_rng(3); xi=[i for i in range(17) if i not in gi]; pl=[]
for k in range(10):
    Z=X.copy()
    for d in set(S): i=np.flatnonzero(S==d); Z[np.ix_(i,xi)]=X[np.ix_(r.permutation(i),xi)]
    p=fit(Z[tr],Y[tr])(Z[te]); d=days_better(lg,(p-yt)**2,st); pl.append((d.mean(),(d>0).sum()))
print("placebo, added readings of another case of the same day: gain %.5f (highest %.5f), days better %.0f"%(np.mean([a for a,_ in pl]),max(a for a,_ in pl),np.mean([b for _,b in pl])))
# other fitting windows
D_=sorted(set(S)); 
for nm,a,b in (("fit December, judge Oct-Nov",te,tr),("fit first 11 days, judge the other 29",np.isin(S,D_[:11]),np.isin(S,D_[11:])),("fit last 11 fitting days",np.isin(S,D_[11:22]),te),("odd days fit, even days judge",np.isin(S,D_[::2]),np.isin(S,D_[1::2]))):
    q1,q2=fit(X[a][:,gi],Y[a])(X[b][:,gi]),fit(X[a],Y[a])(X[b]); d=days_better((q1-Y[b])**2,(q2-Y[b])**2,S[b]); print(nm,"| benchmark %.6f all 17 %.6f gain %.5f"%(B(q1,Y[b]),B(q2,Y[b]),d.mean()),rng_(d),"days better %d of %d"%((d>0).sum(),len(d)))
for lam in (1.,100.):
    q1,q2=fit(X[tr][:,gi],Y[tr],lam)(X[te][:,gi]),fit(X[tr],Y[tr],lam)(X[te]); print("penalty",lam,"%.6f %.6f"%(B(q1,yt),B(q2,yt)))
# inside distance bands and segments
dw=np.array([float(r["distance_w"]) for r in U])[te]
for a,b in ((1.5,2.5),(2.5,4),(4,6),(6,10),(10,1e9)):
    i=np.flatnonzero((dw>=a)&(dw<b)); o=i[np.argsort(pa[i],kind="stable")]; q=np.array_split(o,3); print("distance %g to %g widths: cases %d reached %.3f | thirds promised/observed "%(a,b,len(i),yt[i].mean())+"  ".join("%.2f/%.2f"%(pa[x].mean(),yt[x].mean()) for x in q),"| benchmark %.5f all 17 %.5f"%(lg[i].mean(),la[i].mean()))
for nm,k,v in (("support","sup",1),("resistance","sup",0),("expiry day","exp",1),("other days","exp",0),("put","put",1),("call","put",0)):
    i=X[te][:,ALL.index(k)]==v; print("%-11s cases %5d days %2d promised %.3f observed %.3f benchmark %.5f all 17 %.5f"%(nm,i.sum(),len(set(st[i])),pa[i].mean(),yt[i].mean(),lg[i].mean(),la[i].mean()))
mv=np.quantile(X[te][:,ALL.index("lrg")],[0,.25,.5,.75,1])
o=np.argsort(pa,kind="stable")
print("ten bins with ranges (observed less promised)")
for q in np.array_split(o,10):
    ds=sorted(set(st)); n=np.array([(st[q]==d).sum() for d in ds]); g=np.array([(yt[q]-pa[q])[st[q]==d].sum() for d in ds]); k=np.random.default_rng(1).integers(0,len(ds),(10000,len(ds))); v=g[k].sum(1)/np.maximum(n[k].sum(1),1); print("%.3f -> %.3f gap %+.3f"%(pa[q].mean(),yt[q].mean(),(yt[q]-pa[q]).mean()),np.quantile(v,[.025,.975]).round(3))
