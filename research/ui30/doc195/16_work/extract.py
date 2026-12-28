# One small copy of NIFTY's one-minute bars out of the four-year database (read only). Index and nearest future. Normal sessions only.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import sqlite3,time,sys,numpy as np
t=time.time(); con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); NB=375
def table(cur):
    D={}
    for ts,o,h,l,c in cur:
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: D.setdefault(ts[:10],np.full((NB,4),np.nan))[m]=(o,h,l,c)
    return D
def fill(a):                                                        # a missing minute stands still at the last close
    f=np.flatnonzero(np.isfinite(a[:,3]))[0]; a[:f]=a[f,0]
    for m in range(1,NB):
        if not np.isfinite(a[m,3]): a[m]=a[m-1,3]
    return a
if sys.argv[1]=="spot":
    D=table(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' order by ts"))
else:                                                               # nearest future on each day; roll on the day after expiry
    D={}
    for (e,) in con.execute("select distinct expiry from bars where kind='fut' order by expiry").fetchall():
        for d,a in table(con.execute("select ts,o,h,l,c from bars where kind='fut' and expiry=? and strike=0 and right='' and interval='1minute'",(e,))).items(): D.setdefault(d,a)
days=sorted(d for d in D if np.isfinite(D[d][:,3]).sum()>=300); have=np.array([np.isfinite(D[d][:,3]).sum() for d in days])
B=np.stack([fill(D[d]) for d in days]); print(sys.argv[1],"days",len(days),days[0],days[-1],"minutes per day",have.min(),np.median(have),"dropped",sorted(set(D)-set(days)))
rng=(B[:,:,1]-B[:,:,2])/B[:,:,3]; i=np.argwhere(rng>.006); print("minutes with a range over 0.6 %:",[(days[a],int(m),round(float(100*rng[a,m]),2)) for a,m in i][:40])
j=np.abs(B[:,1:,0]-B[:,:-1,3])/B[:,:-1,3]; k=np.argwhere(j>.003); print("jumps between minutes over 0.3 %:",[(days[a],int(m)+1,round(float(100*j[a,m]),2)) for a,m in k][:40])
np.savez_compressed(f"{sys.argv[1]}.npz",days=np.array(days),bars=B.astype("f4")); print(os.path.getsize(f"{sys.argv[1]}.npz")//1024,"KB",round(time.time()-t,1),"s")
