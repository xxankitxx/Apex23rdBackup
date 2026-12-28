import sqlite3,numpy as np,os,sys,time
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
EXP=dict(con.execute("select day,expiry from expiries")); NB=375
days=sorted(d for (d,) in con.execute("select distinct substr(ts,1,10) from bars where kind='opt' and interval='1minute'") if d<'2026-10-17')
daily=[]
t0=time.time()
for d in days:
    p=f'{OUT}/{d}.npz'
    if os.path.exists(p): continue
    sp=np.full((NB,4),np.nan,'f4')
    for ts,*v in con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: sp[m]=v
    if np.isfinite(sp[:,3]).sum()<300: continue
    lo=float(np.floor(np.nanmin(sp[:,2])/50)*50-150); hi=float(np.ceil(np.nanmax(sp[:,1])/50)*50+150); O={}
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and strike between ? and ? and ts between ? and ?",(EXP[d],lo,hi,d+" 09:15",d+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((int(k),r[0]),np.full((NB,4),np.nan,'f4'))[m]=v
    ks=[k for k,a in O.items() if np.isfinite(a[:,3]).sum()>200]
    np.savez_compressed(p,sp=sp,k=np.array([k for k,_ in ks]),r=np.array([r for _,r in ks]),o=np.stack([O[k] for k in ks]) if ks else np.zeros((0,NB,4)),exp=EXP[d])
print('done',len(os.listdir(OUT)),time.time()-t0)
