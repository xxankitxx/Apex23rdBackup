"""Part 1a and 1b: the document's arrival figures from 195J, then my own refit from 195E."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,csv,math,json,collections
D="D:/ApexOptions/docs/"
def read(p):
    with open(p,encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
out={}
# ---- a. figures as saved
J=[r for r in read(D+"195J_DECEMBER_VALIDATION_25DEC.csv") if r["approach_expanded"]!=""]
y=np.array([r["outcome"]!="untouched" for r in J],float); day=np.array([r["session"] for r in J])
P={k:np.array([float(r["approach_"+k]) for r in J]) for k in ("prior","geometry","expanded")}
print("rows with an arrival forecast",len(J),"days",len(set(day)),min(day),max(day),"reached",int(y.sum()),"%.4f"%y.mean())
for k,p in P.items(): print(k,"Brier %.6f"%np.mean((p-y)**2),"mean promised %.4f"%p.mean())
ds=sorted(set(day)); L={k:(p-y)**2 for k,p in P.items()}
d1=np.array([(L["geometry"]-L["expanded"])[day==d].mean() for d in ds]); d0=np.array([(L["prior"]-L["geometry"])[day==d].mean() for d in ds])
def rng_(v,seed,n): q=np.random.default_rng(seed).choice(v,(n,len(v)),replace=True).mean(1); return np.quantile(q,[.025,.975])
print("geometry - expanded: days better",int((d1>0).sum()),"of",len(ds),"mean %.6f"%d1.mean(),"their range",rng_(d1,195,5000).round(6),"mine",rng_(d1,17,10000).round(6),"smallest day %.6f largest %.6f"%(d1.min(),d1.max()))
print("prior - geometry: days better",int((d0>0).sum()),"mean %.6f"%d0.mean(),rng_(d0,17,10000).round(6))
t=d1.mean()/(d1.std(ddof=1)/math.sqrt(len(d1))); print("t over days %.2f"%t)
o=np.argsort(P["expanded"],kind="stable")
for q in np.array_split(o,4): print("quarter",len(q),"promised %.3f observed %.3f"%(P["expanded"][q].mean(),y[q].mean()),"days",len(set(day[q])))
print("ten bins, expanded"); 
for q in np.array_split(o,10): print(len(q),"%.3f %.3f"%(P["expanded"][q].mean(),y[q].mean()),end=" | ")
print()
# rows of 195J without arrival forecast
A=read(D+"195J_DECEMBER_VALIDATION_25DEC.csv"); print("195J rows",len(A),collections.Counter(r["outcome"] for r in A if r["approach_expanded"]==""),"without forecast; of them touched first",sum(1 for r in A if r["approach_expanded"]=="" and r["contact_s"]!=""))
# ---- b. own refit
R=read(D+"195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv"); print("195E rows",len(R),collections.Counter(r["outcome"] for r in R),"censored with a seen touch",sum(1 for r in R if r["outcome"]=="censored" and r["contact_s"]!=""),"days",len(set(r["session"] for r in R)))
f=lambda r,k: float(r[k])
def feats(r):
    d=f(r,"distance_w"); m=max(-8,min(8,f(r,"move60_w"))); rg=f(r,"range_w"); q=f(r,"queue_imbalance"); s=f(r,"spread_w")
    return dict(sup=float(r["side"]=="support"),logd=math.log(d),dcap=min(d,10.),exp=float(r["expiry_day"]),put=float(r["rr"]=="PE"),mv=m,amv=abs(m),lrg=math.log1p(rg),lch=math.log1p(f(r,"churn_w")),
        lw=math.log(f(r,"width_pct")),spr=s,q=q,sw=float(r["source"]=="swing"),pr=float(r["source"]=="prior"),op=float(r["source"]=="opening"),eff=f(r,"move60_w")/(rg+1),qs=q*s)
U=[r for r in R if r["outcome"]!="censored"]; F=[feats(r) for r in U]; Y=np.array([r["outcome"]!="untouched" for r in U],float); S=np.array([r["session"] for r in U])
tr=S<"2026-12-01"; te=~tr; print("fit",int(tr.sum()),"cases",len(set(S[tr])),"days, reached %.4f"%Y[tr].mean(),"| judge",int(te.sum()),"cases",len(set(S[te])),"days")
def fit(X,y,lam=10.):
    mu,sd=X.mean(0),X.std(0); sd=np.where(sd<1e-8,1,sd); Z=lambda A: np.column_stack([np.ones(len(A)),np.clip((A-mu)/sd,-5,5)])
    A=Z(X); b=np.zeros(A.shape[1]); b[0]=math.log(y.mean()/(1-y.mean())); pen=np.r_[0,np.full(A.shape[1]-1,lam)]
    for _ in range(50):
        p=1/(1+np.exp(-A@b)); g=A.T@(y-p)-pen*b; H=(A*(p*(1-p))[:,None]).T@A+np.diag(pen); s=np.linalg.solve(H,g); b+=s
        if abs(s).max()<1e-9: break
    return lambda Q: 1/(1+np.exp(-Z(Q)@b))
G=["sup","logd","dcap","exp","put"]; ALL=list(F[0]); M=lambda ks: np.array([[r[k] for k in ks] for r in F])
sets={"always the same":None,"distance only":["logd","dcap"],"side, expiry, put only":["sup","exp","put"],"distance benchmark (5)":G,"benchmark + range of the last minute":G+["lrg"],"benchmark + range + path length":G+["lrg","lch"],
 "distance + range (3)":["logd","dcap","lrg"],"all 17":ALL,"all but movement":[k for k in ALL if k not in ("lrg","lch","mv","amv","eff","lw")],"all but queue":[k for k in ALL if k not in ("q","qs")]}
pred={}
for n,ks in sets.items():
    p=np.full(int(te.sum()),Y[tr].mean()) if ks is None else fit(M(ks)[tr],Y[tr])(M(ks)[te]); pred[n]=p
yt=Y[te]; st=S[te]; dst=sorted(set(st)); base=(pred["distance benchmark (5)"]-yt)**2
for n,p in pred.items():
    l=(p-yt)**2; dd=np.array([(base-l)[st==d].mean() for d in dst]); print("%-38s Brier %.6f"%(n,l.mean()),"| against the benchmark: days better %2d, mean %+.5f"%((dd>0).sum(),dd.mean()),rng_(dd,17,10000).round(5))
# agreement with the saved forecasts
print("largest difference from the saved forecast: benchmark %.6f, all 17 %.6f"%(abs(pred["distance benchmark (5)"]-P["geometry"]).max(),abs(pred["all 17"]-P["expanded"]).max()))
np.savez("a1.npz",te=np.flatnonzero(te),y=yt,day=st,**{"p%d"%i:pred[n] for i,n in enumerate(pred)},names=np.array(list(pred)))
