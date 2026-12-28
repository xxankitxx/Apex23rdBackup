"""Reads yopt/*.npy and spot_years.npz. Options over two earlier years: promised 5 to 95 in 100 against seen, with three ways to get the usual movement. Nothing is fitted here."""
from f0 import *
import sys,csv,sqlite3; sys.dont_write_bytecode=True; sys.path.insert(0,"."); import chance_reached as C
ST,RE=np.array(C.STEPS,float),np.array(C.REACHED,float)/C.LOOKS; PR=np.arange(5,100,10); RC=np.interp(-PR/100,-RE,ST); H=(5,10,20)
# 1. do the one-minute bars and the one-second tapes measure the same movement?
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); B={}
for ts,c in con.execute("select ts,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts>='2026-10-19'"):
    m=int(ts[11:13])*60+int(ts[14:16])-555
    if 0<=m<375: B.setdefault(ts[:10],np.full(375,np.nan))[m]=c
def mean30(c): ch=np.abs(np.diff(c)); return np.nanmean([np.nanmean(ch[max(0,s-30):s-1]) for s in range(10,336,5)])
both=[]
for p in sorted(glob.glob("cases/*.npz")):
    d=p[-14:-4]
    if d in B and np.isfinite(B[d]).sum()>300: z=np.load(p); i=z["idx"]; both.append((d,np.nanmean(i[:,5])*.7979,mean30(B[d])))
if both: b=np.array([x[1:] for x in both]); print("same days in both sources %d (%s to %s): average minute change of NIFTY, tape %.2f, bars %.2f"%(len(b),both[0][0],both[-1][0],*b.mean(0)))
# 2. usual movement of NIFTY: average of the 20 sessions before, from every session
z=np.load("spot_years.npz"); D=list(map(str,z["days"])); A=z["a"].astype(float); av=[]
for a in A:
    ok=np.isfinite(a[:,3]); j=np.where(ok,np.arange(375),-1); np.maximum.accumulate(j,out=j); f=int(np.argmax(ok)); j[j<0]=f; ch=np.abs(np.diff(np.r_[a[f,0],a[j,3]])); av.append(np.mean([ch[max(0,s-30):s].mean() for s in range(5,336,5)]))
av=np.array(av); n20=np.array([av[max(0,i-20):i].mean() if i>=5 else np.nan for i in range(len(av))])
F=sorted(glob.glob("yopt/*.npy")); R=[];Q=[]
for f in F: x=np.load(f); R.append(x); Q+=[f[-14:-4]]*len(x)
R=np.concatenate(R); Q=np.array(Q); QC=np.unique(Q,return_inverse=True)[1]; U=sorted(set(Q)); _n=np.bincount(QC); _m=np.bincount(QC,weights=R[:,6])/_n; own=dict(zip(sorted(set(Q)),_m)); ix={d:D.index(d) for d in U}; print("option sessions",len(U),U[0],U[-1],"moments",len(R),"expiry sessions",len({d for d in U if R[Q==d,2].any()}))
prev={d:(np.mean([own[e] for e in U if 0<ix[d]-ix[e]<=20]) if sum(0<ix[d]-ix[e]<=20 for e in U)>=3 else np.nan) for d in U}
per=np.array(["%s %s"%(q[:4],"Jan-Jun" if q[5:7]<"07" else "Jul-Dec") for q in Q]); ex=R[:,2]==1; print("average minute change of the option by half-year:",{str(q):round(float(R[per==q,6].mean()),1) for q in sorted(set(per))}, "| option divided by NIFTY, by half-year:",{str(q):round(float(np.mean([own[d]/av[ix[d]] for d in sorted(set(Q[per==q]))])),2) for q in sorted(set(per))})
out=[]
for lab,us in (("built in, 4.8",np.full(len(R),4.8)),("the option's own last 20 sessions",np.array([prev[q] for q in Q])),("two thirds of NIFTY's last 20 sessions",np.array([n20[ix[q]]*4.8/7.2 for q in Q]))):
    print("\nusual movement:",lab); good=np.isfinite(us); mv=(R[:,6]+us)/2
    S=[("all",good,(7,10))]+[("up",good,(7,)),("down",good,(10,)),("ordinary days",good&~ex,(7,10)),("expiry days",good&ex,(7,10))]+[(q,good&(per==q),(7,10)) for q in sorted(set(per))]
    for nm,g,cs in S:
        for k,h in enumerate(H):
            if h!=10 and nm!="all" and nm!="expiry days": continue
            f=mv[g]*math.sqrt(h); x=np.concatenate([R[g,c+k]/f for c in cs]); ds,qi=np.unique(np.concatenate([QC[g]]*len(cs)),return_inverse=True); seen=np.array([(x>=r-1e-9).mean()*100 for r in RC]); e=seen-PR; w=int(np.argmax(abs(e))); N=np.bincount(qi); G=np.bincount(qi,weights=(x>=RC[w]-1e-9).astype(float)); lo,hi=ratio_range(G,N); out.append([lab,nm,h,len(x),len(ds)]+seen.round(1).tolist())
            print("%-14s %2d min cases %6d days %3d"%(nm,h,len(x),len(ds))," ".join("%5.1f"%v for v in seen)," widest %+.1f (%+.1f to %+.1f) mean %.1f"%(e[w],100*lo-PR[w],100*hi-PR[w],abs(e).mean()))
with open("years_option.csv","w",newline="",encoding="utf-8") as f: w=csv.writer(f); w.writerow(["usual","part","minutes","cases","sessions"]+["seen when %d is said"%p for p in PR]); w.writerows(out)
