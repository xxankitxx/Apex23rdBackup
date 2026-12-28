from f0 import *
z=np.load("spot_years.npz"); D=list(map(str,z["days"])); A=z["a"].astype(float); a1=[];a2=[];a3=[]
for a in A:
    ok=np.isfinite(a[:,3]); j=np.where(ok,np.arange(375),-1); np.maximum.accumulate(j,out=j); f=int(np.argmax(ok)); j[j<0]=f; ch=np.abs(np.diff(np.r_[a[f,0],a[j,3]]))
    a1.append(np.mean([ch[max(0,s-30):s].mean() for s in range(5,336,5)])); a2.append(ch[1:336].mean()); a3.append(ch[1:375].mean())
a1,a2,a3=map(np.array,(a1,a2,a3)); r=lambda x:np.array([x[i-20:i].mean() for i in range(20,len(x))])
print("20-session average, my definition / plain average of the minute changes 09:15 to 14:50: %.3f (5%% to 95%% of days %.3f to %.3f)"%((r(a1)/r(a2)).mean(),*np.quantile(r(a1)/r(a2),[.05,.95]))); print("same against the whole session to 15:30: %.3f"%(r(a1)/r(a3)).mean())
u=r(a1); print("20-session usual movement of NIFTY, over the years: lowest %.1f, middle %.1f, highest %.1f; on 16 Oct 2026 %.1f"%(u.min(),np.median(u),u.max(),u[-1]))
# the tapes: usual of the 20 sessions before each December day, against 7.2
R=[]
for p in sorted(glob.glob("cases/*.npz")): R.append((p[-14:-4],np.nanmean(np.load(p)["idx"][:,5])*.7979))
v=np.array([x[1] for x in R]); d=[x[0] for x in R]; k=[i for i,x in enumerate(d) if x>="2026-12-01"]; w=np.array([v[max(0,i-20):i].mean() for i in k]); print("usual movement of the 20 sessions before each December day: %.1f to %.1f, December itself %.1f"%(w.min(),w.max(),v[k].mean()))
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"."); import chance_reached as C
for us in (3.3,4.3,7.2): print("NIFTY 25 points in 10 minutes, recent %.1f usual %.1f: %.0f in 100"%(us,us,C.chance_reached(25,us,10,us)))
print("table option (ordinary, 4.8 a minute)"); print("points"," ".join("%5d"%x for x in (5,10,15,20,30,40)))
for m,n in ((1.5,"90 s"),(5,"5 min"),(10,"10 min"),(20,"20 min")): print("%6s"%n," ".join("%5.0f"%C.chance_reached(x,4.8,m,4.8) for x in (5,10,15,20,30,40)))
print("table NIFTY (ordinary, 7.2 a minute)"); print("points"," ".join("%5d"%x for x in (10,20,30,50,75,100)))
for m,n in ((1.5,"90 s"),(5,"5 min"),(10,"10 min"),(20,"20 min")): print("%6s"%n," ".join("%5.0f"%C.chance_reached(x,7.2,m,7.2) for x in (10,20,30,50,75,100)))
