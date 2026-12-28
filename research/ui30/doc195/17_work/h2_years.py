"""Reads spot_years.npz. Promised 5 to 95 in 100 against seen, by half-year; usual movement as built in (7.2) and as the average of the 20 sessions before."""
from f0 import *
import sys,csv; sys.dont_write_bytecode=True; sys.path.insert(0,"."); import chance_reached as C
ST,RE=np.array(C.STEPS,float),np.array(C.REACHED,float)/C.LOOKS; PR=np.arange(5,100,10); RC=np.interp(-PR/100,-RE,ST); z=np.load("spot_years.npz"); D=list(map(str,z["days"])); A=z["a"].astype(float); H=(5,10,20)
rows=[]; av=[]
for i,d in enumerate(D):
    a=A[i]; c=a[:,3]; ok=np.isfinite(c); j=np.where(ok,np.arange(375),-1); np.maximum.accumulate(j,out=j); f=np.argmax(ok); j[j<0]=f; c=c[j]; hi=np.where(np.isfinite(a[:,1]),a[:,1],c); lo=np.where(np.isfinite(a[:,2]),a[:,2],c); op=a[f,0]; ch=np.abs(np.diff(np.r_[op,c])); day=[]
    for s in range(5,336,5):                              # price at 09:20 = close of the 09:19 minute
        if not ok[max(0,s-3):s].any(): continue
        p=c[s-1]; m=ch[max(0,s-30):s].mean(); day.append(m); rows.append([i,s,p,m]+[hi[s:s+h].max()-p for h in H]+[p-lo[s:s+h].min() for h in H])
    av.append(np.mean(day))
R=np.array(rows); av=np.array(av); past=np.array([av[max(0,i-20):i].mean() if i>=5 else np.nan for i in range(len(av))]); per=np.array(["%s %s"%(d[:4],"Jan-Jun" if d[5:7]<"07" else "Jul-Dec") for d in D])
print("average minute change by half-year:",{str(q):round(float(av[per==q].mean()),1) for q in sorted(set(per))}); out=[]
for lab,us in (("usual movement built in, 7.2",np.full(len(D),7.2)),("usual movement = the 20 sessions before",past)):
    print("\n",lab); u=us[R[:,0].astype(int)]; good=np.isfinite(u); mv=(R[:,3]+u)/2
    for q in ["all"]+sorted(set(per)):
        for k,h in enumerate(H):
            g=good if q=="all" else good&(per[R[:,0].astype(int)]==q); f=mv[g]*math.sqrt(h); x=np.r_[R[g,4+k]/f,R[g,7+k]/f]; seen=np.array([(x>=r-1e-9).mean()*100 for r in RC]); e=seen-PR; out.append([lab,q,h,g.sum(),len(set(R[g,0]))]+seen.round(1).tolist())
            if q=="all" or h==10: print("%-13s %2d min moments %6d sessions %4d"%(q,h,g.sum(),len(set(R[g,0])))," ".join("%5.1f"%v for v in seen)," widest %+.1f mean %.1f"%(e[np.argmax(abs(e))],abs(e).mean()))
with open("years_nifty.csv","w",newline="",encoding="utf-8") as f: w=csv.writer(f); w.writerow(["usual","period","minutes","moments","sessions"]+["seen when %d is said"%p for p in PR]); w.writerows(out)
