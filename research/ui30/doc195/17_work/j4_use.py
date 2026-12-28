"""The function where it would be used: at the document's December levels, and in the minutes the live pair held a trade."""
from f0 import *
import csv,sys; sys.dont_write_bytecode=True; sys.path.insert(0,"."); import chance_reached as C
ST,RE=np.array(C.STEPS,float),np.array(C.REACHED,float)/C.LOOKS; WN=["90 s","5 min","10 min","20 min"]
fn=lambda d,mv,mins,us: np.interp(np.abs(d)/((mv+us)/2*np.sqrt(mins)),ST,RE)
def tell(nm,P,Y,day):
    ds=sorted(set(day)); N=np.array([(day==x).sum() for x in ds]); G=np.array([(Y-P)[day==x].sum() for x in ds]); lo,hi=ratio_range(G,N); bn=np.minimum((P*10).astype(int),9); g=[(Y[bn==b].mean()-P[bn==b].mean(),(bn==b).sum()) for b in range(10) if (bn==b).any()]
    print("%-46s n %5d days %2d promised %5.1f seen %5.1f gap %+5.1f (%+.1f to %+.1f) mean gap of bins %.1f"%(nm,len(P),len(ds),100*P.mean(),100*Y.mean(),100*(Y-P).mean(),100*lo,100*hi,100*sum(abs(a)*n for a,n in g)/len(P)))
# a. the document's December level cases
L={}
for p in sorted(glob.glob("use/2026-12-*.npz")):
    z=np.load(p); K=list(map(str,z["keys"]))
    for r in z["lev"]: L[p[-14:-4],K[int(r[0])],round(float(r[1]),2)]=r
R=[]
with open("D:/ApexOptions/docs/195J_DECEMBER_VALIDATION_25DEC.csv",encoding="utf-8-sig",newline="") as f: R=[r for r in csv.DictReader(f) if r["approach_expanded"]!=""]
P=[];Y=[];G=[];Q=[];D=[];side=[];ex=[];src=[];dw=[]; base={d:None for d in []}; miss=0
import datetime as dt
for r in R:
    b=dt.datetime.fromisoformat(r["session"]+"T09:00:00+05:30").timestamp(); x=L.get((r["session"],r["key"],round(float(r["level_epoch"])-b,2)))
    if x is None or not np.isfinite(x[3]): miss+=1; continue
    d=(float(r["distance_w"])-1)*float(r["width"]); P.append(float(fn(d,x[3],1.5,4.8))); Y.append(r["outcome"]!="untouched"); G.append(float(r["approach_geometry"])); Q.append(float(r["approach_expanded"])); D.append(r["session"]); side.append(r["side"]); ex.append(r["expiry_day"]=="1"); src.append(r["source"]); dw.append(float(r["distance_w"]))
P,Y,G,Q=np.array(P),np.array(Y,float),np.array(G),np.array(Q); D,side,ex,src,dw=map(np.array,(D,side,ex,src,dw)); print("level cases",len(P),"without a movement record",miss)
ds=sorted(set(D)); e=lambda p:(p-Y)**2
print("error: 5-reading benchmark %.5f, 17 readings %.5f, this function (three readings, never saw a level) %.5f"%(e(G).mean(),e(Q).mean(),e(P).mean()))
for nm,p in (("benchmark less this function",G),("17 readings less this function",Q)): v=np.array([(e(p)-e(P))[D==x].mean() for x in ds]); print(nm,"%+.5f (%+.5f to %+.5f), this function better on %d of %d days"%(v.mean(),*rng_(v),(v>0).sum(),len(ds)))
for nm,k in [("all levels",D==D),("support",side=="support"),("resistance",side=="resistance"),("expiry days",ex),("ordinary days",~ex)]+[("source "+s,src==s) for s in sorted(set(src))]: tell(nm,P[k],Y[k],D[k])
o=np.argsort(P,kind="stable"); print("ten equal groups, promised/seen:"," ".join("%.0f/%.0f"%(100*P[q].mean(),100*Y[q].mean()) for q in np.array_split(o,10)))
# b. minutes in which the pair held a trade
g=np.random.default_rng(195019); M=[];DD=[]
for p in sorted(glob.glob("use/2026-*.npz")):
    h=np.load(p)["held"]
    if len(h): M.append(h); DD+=[p[-14:-4]]*len(h)
M=np.concatenate(M); DD=np.array(DD); T=np.array([f"{d}|{int(n)}" for d,n in zip(DD,M[:,0])])
for part,k0 in (("December",DD>="2026-12-01"),("19 Oct to 30 Nov",DD<"2026-12-01")):
    print("\nPAIR,",part,"trades",len(set(T[k0])),"days",len(set(DD[k0])),"held minutes",k0.sum(),"average minute change of the option %.2f"%np.nanmean(M[k0,8]))
    for nm,ci,ma,us,lo,hi in (("held option",10,8,4.8,1,40),("NIFTY meanwhile",21,19,7.2,3,120)):
        q=np.exp(g.uniform(math.log(lo),math.log(hi),(len(M),2)))
        for h in range(4):
            u,d=M[:,ci+2*h],M[:,ci+2*h+1]; k=k0&np.isfinite(u)&np.isfinite(d)&np.isfinite(M[:,ma])&(M[:,9]<=5); PP=np.r_[fn(q[k,0],M[k,ma],HM[h],us),fn(q[k,1],M[k,ma],HM[h],us)]; YY=np.r_[u[k]>=q[k,0]-1e-6,d[k]>=q[k,1]-1e-6].astype(float); n=k.sum(); tell("%s %s"%(nm,WN[h]),PP,YY,np.r_[DD[k],DD[k]])
            if h in (1,2): tell("    up",PP[:n],YY[:n],DD[k]); tell("    down",PP[n:],YY[n:],DD[k])
    f=k0&(M[:,4]==0)&np.isfinite(M[:,8])
    for pc,way,ci in ((10,"up",10),(20,"up",10),(10,"down",11)):
        for h in (2,3): x=M[:,ci+2*h]; k=f&np.isfinite(x); q=pc/100*M[k,7]; tell("at the purchase: %d %% %s within %s"%(pc,way,WN[h]),fn(q,M[k,8],HM[h],4.8),(x[k]>=q-1e-6).astype(float),DD[k])
