"""Promised against seen without any drawing of distances: every December moment is asked at the ten distances where the function says 5, 15 ... 95 in 100."""
from f0 import *
import csv,sys; sys.dont_write_bytecode=True; sys.path.insert(0,"."); import chance_reached as C
ST,RE=np.array(C.STEPS,float),np.array(C.REACHED,float)/C.LOOKS; PR=np.arange(5,100,10); RC=np.interp(-PR/100,-RE,ST); WN=["90 s","5 min","10 min","20 min"]; out=[]
A,DA=load("opt","judge"); I,DI=load("idx","judge"); X={d for d,e in zip(DA,A[:,8]) if e}
for nm,a,d,cu,cd,us,ri in (("option",A,DA,20,24,4.8,16),("NIFTY",I,DI,9,13,7.2,5)):
    m=(a[:,ri]*.7979+us)/2; e=np.array([x in X for x in d]); c=a[:,1]==0 if nm=="option" else None; ds=sorted(set(d))
    S={"all":(1,1,None),"up":(1,0,None),"down":(0,1,None),"ordinary days":(1,1,~e),"expiry days":(1,1,e)}
    if nm=="option": S.update({"calls":(1,1,c),"puts":(1,1,~c),"calls up":(1,0,c),"calls down":(0,1,c),"puts up":(1,0,~c),"puts down":(0,1,~c)})
    for g,(u,w,k) in S.items():
        for h in range(4):
            ok=np.isfinite(a[:,cu+h])&np.isfinite(a[:,cd+h]); ok=ok if k is None else ok&k; f=m[ok]*math.sqrt(HM[h]); x=np.concatenate(([a[ok,cu+h]/f] if u else [])+([a[ok,cd+h]/f] if w else [])); dd=np.concatenate([d[ok]]*(u+w)); dz=sorted(set(dd)); N=np.array([(dd==q).sum() for q in dz])
            for p,r in zip(PR,RC):
                hit=x>=r-1e-9; H=np.array([hit[dd==q].sum() for q in dz]); lo,hi=ratio_range(H,N); out.append([nm,WN[h],g,int(p),round(float(r),3),len(x),len(dz),int(hit.sum()),round(100*hit.mean(),1),round(100*lo,1),round(100*hi,1)])
with open("judge_table.csv","w",newline="",encoding="utf-8") as f: w=csv.writer(f); w.writerow("price,window,part,promised in 100,times the usual distance,cases,days,reached,seen in 100,low,high".split(",")); w.writerows(out)
print("promised".ljust(34)," ".join("%5d"%p for p in PR)," widest gap, mean gap")
for i in range(0,len(out),10):
    r=out[i:i+10]; g=np.array([x[8]-x[3] for x in r]); print(("%s %s %s"%(r[0][0],r[0][2],r[0][1])).ljust(34)," ".join("%5.1f"%x[8] for x in r),"  %+.1f  %.1f"%(g[np.argmax(abs(g))],abs(g).mean()),"cases",r[0][5],"days",r[0][6],"| outside the range:",sum(not x[9]<=x[3]<=x[10] for x in r))
