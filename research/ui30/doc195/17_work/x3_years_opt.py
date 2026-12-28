"""Limit of use, options in the two earlier years: every third session with real one-minute option bars (last trade), 14 Nov 2024 to 16 Oct 2026.
Same moments (every 5 minutes, 09:20 to 14:50) and same option (strike nearest to 50 points in the money, nearest expiry). Nothing is fitted here."""
from f0 import *
import sqlite3,sys,time
T0=time.time(); LIM=float(sys.argv[1]); z=np.load("spot_years.npz"); D=list(map(str,z["days"])); A=z["a"].astype(float); NB=375; H=(5,10,20)
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
EXP={d:e for d,e in con.execute("select day,expiry from expiries") if e[:2]=="20" and e>=d}; days=[d for d in D if d in EXP and d>="2024-11-14"][::3]
def bars(day,k,r):
    a=np.full((NB,4),np.nan)
    for ts,*v in con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(EXP[day],float(k),r,day+" 09:15",day+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB and v[3] and v[3]>0: a[m]=v
    return a
def fill(a):
    ok=np.isfinite(a[:,3]); j=np.where(ok,np.arange(NB),-1); np.maximum.accumulate(j,out=j); f=int(np.argmax(ok)); j[j<0]=f; c=a[j,3]; return ok,c,np.where(np.isfinite(a[:,1]),a[:,1],c),np.where(np.isfinite(a[:,2]),a[:,2],c),a[f,0]
n=0
for d in days:
    out=f"yopt/{d}.npy"
    if os.path.exists(out): continue
    if time.time()-T0>LIM: print("time",d); break
    _,sc,_,_,_=fill(A[D.index(d)]); C={}; R=[]
    for s in range(5,336,5):
        S=sc[s-1]
        for w,(r,k) in enumerate((("call",50*round((S-50)/50)),("put",50*round((S+50)/50)))):
            if (r,k) not in C: a=bars(d,k,r); C[r,k]=fill(a) if np.isfinite(a[:,3]).sum()>100 else None
            q=C[r,k]
            if q is None or not q[0][max(0,s-3):s].any(): continue
            ok,c,hi,lo,op=q; p=c[s-1]; m=np.abs(np.diff(np.r_[op,c]))[max(0,s-30):s].mean(); R.append([s,w,EXP[d]==d,k,S,p,m]+[hi[s:s+h].max()-p for h in H]+[p-lo[s:s+h].min() for h in H])
    np.save(out,np.array(R,float).reshape(-1,13) if R else np.zeros((0,13))); n+=1
print("sessions wanted",len(days),"done now",n,"%.0f s"%(time.time()-T0))
