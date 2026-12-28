"""1. Is a level reached more often than a price just as far on the other side, at the same second? December cases of the document.
2. Every trade of the live pair (data gaps included): promised against seen at the purchase, up and down."""
from f0 import *
import csv,sys,datetime as dt; sys.dont_write_bytecode=True; sys.path.insert(0,"."); import chance_reached as C
ST,RE=np.array(C.STEPS,float),np.array(C.REACHED,float)/C.LOOKS; fn=lambda d,mv,mins,us: np.interp(np.abs(d)/((mv+us)/2*np.sqrt(mins)),ST,RE)
L={}
for p in sorted(glob.glob("use/2026-12-*.npz")):
    z=np.load(p); K=list(map(str,z["keys"]))
    for r in z["lev"]: L[p[-14:-4],K[int(r[0])],round(float(r[1]),2)]=r
rows=[]
with open("D:/ApexOptions/docs/195J_DECEMBER_VALIDATION_25DEC.csv",encoding="utf-8-sig",newline="") as f:
    for r in csv.DictReader(f):
        if r["approach_expanded"]=="": continue
        x=L.get((r["session"],r["key"],round(float(r["level_epoch"])-dt.datetime.fromisoformat(r["session"]+"T09:00:00+05:30").timestamp(),2)))
        if x is None or not np.isfinite(x[5]+x[6]): continue
        d=(float(r["distance_w"])-1)*float(r["width"]); sup=r["side"]=="support"; rows.append([r["session"],sup,d,float(r["distance_w"]),r["outcome"]!="untouched",(x[6] if sup else x[5])>=d-1e-6,(x[5] if sup else x[6])>=d-1e-6]+[(a>=d-1e-6) if np.isfinite(a) else np.nan for a in ((x[8],x[7]) if sup else (x[7],x[8]))])
Q=np.array([r[0] for r in rows]); A=np.array([r[1:] for r in rows],float); QC=np.unique(Q,return_inverse=True)[1]
print("cases",len(A),"document's own answer and mine agree on %d"%int((A[:,3]==A[:,4]).sum()))
def cmp(nm,k,a,b):
    k=k&np.isfinite(A[:,a]+A[:,b]); n=np.bincount(QC[k],minlength=18); g=np.bincount(QC[k],weights=(A[k,a]-A[k,b]),minlength=18); lo,hi=ratio_range(g,n); print("%-46s n %5d level %5.1f other side %5.1f difference %+.1f (%+.1f to %+.1f)"%(nm,k.sum(),100*A[k,a].mean(),100*A[k,b].mean(),100*g.sum()/n.sum(),100*lo,100*hi))
al=np.ones(len(A),bool); s=A[:,0]==1; w=A[:,2]
cmp("90 seconds, all levels",al,4,5); cmp("  support (below) against the same way up",s,4,5); cmp("  resistance (above) against the same way down",~s,4,5)
for lo,hi in ((0,3),(3,6),(6,10),(10,1e9)): cmp("  %g to %g widths away"%(lo,hi),(w>lo)&(w<=hi),4,5)
cmp("5 minutes, all levels",al,6,7); cmp("  support against the same way up",s,6,7); cmp("  resistance against the same way down",~s,6,7)
M=[];DD=[]
for p in sorted(glob.glob("use2/2026-*.npz")):
    h=np.load(p)["held"]
    if len(h): M.append(h); DD+=[p[-14:-4]]*len(h)
M=np.concatenate(M); DD=np.array(DD); T=len({(d,int(n)) for d,n in zip(DD,M[:,0])}); print("\npair: trades",T,"held minutes",len(M))
for part,k0 in (("19 Oct to 30 Nov",DD<"2026-12-01"),("December",DD>="2026-12-01")):
    f=k0&(M[:,4]==0)&np.isfinite(M[:,8])
    for nm,bk in (("both books",M[:,1]>=0),("Pullback",M[:,1]==1),("Breakout",M[:,1]==0)):
        for pc,h,wn in ((10,2,"10 min"),(10,3,"20 min"),(20,3,"20 min")):
            o=[]
            for way,c in (("up",10),("down",11)):
                x=M[:,c+2*h]; k=f&bk&np.isfinite(x); q=pc/100*M[k,7]; y=(x[k]>=q-1e-6); P=fn(q,M[k,8],HM[h],4.8); qc=np.unique(DD[k],return_inverse=True)[1]; lo,hi=ratio_range(np.bincount(qc,weights=y-P),np.bincount(qc)); o.append("%s promised %.0f seen %.0f (%d of %d, gap %+.0f to %+.0f)"%(way,100*P.mean(),100*y.mean(),y.sum(),len(y),100*lo,100*hi))
            print("%-17s %-10s %2d %% in %s: "%(part,nm,pc,wn)," | ".join(o))
# held minutes, all trades
g=np.random.default_rng(195019)
for part,k0 in (("19 Oct to 30 Nov",DD<"2026-12-01"),("December",DD>="2026-12-01")):
    for nm,ci,ma,us,lo_,hi_ in (("held option",10,8,4.8,1,40),("NIFTY meanwhile",21,19,7.2,3,120)):
        q=np.exp(g.uniform(math.log(lo_),math.log(hi_),(len(M),2)))
        for h,wn in enumerate(("90 s","5 min","10 min","20 min")):
            u,d=M[:,ci+2*h],M[:,ci+2*h+1]; k=k0&np.isfinite(u)&np.isfinite(d)&np.isfinite(M[:,ma])&(M[:,9]<=5); P=np.r_[fn(q[k,0],M[k,ma],HM[h],us),fn(q[k,1],M[k,ma],HM[h],us)]; Y=np.r_[u[k]>=q[k,0]-1e-6,d[k]>=q[k,1]-1e-6].astype(float); qc=np.unique(np.r_[DD[k],DD[k]],return_inverse=True)[1]; lo,hi=ratio_range(np.bincount(qc,weights=Y-P),np.bincount(qc)); print("%-17s %-15s %-6s minutes %4d days %2d promised %.1f seen %.1f gap %+.1f (%+.1f to %+.1f)"%(part,nm,wn,k.sum(),qc.max()+1,100*P.mean(),100*Y.mean(),100*(Y-P).mean(),100*lo,100*hi))
