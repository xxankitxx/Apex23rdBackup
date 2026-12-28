"""one npz per bench day: spot (375x4), future typical price+volume, near-week option bars (o,h,l,c,v); from the history db (read only)."""
import sqlite3,numpy as np,sys,os,collections
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
EXP=dict(con.execute("select day,expiry from expiries")); mi=lambda ts:int(ts[11:13])*60+int(ts[14:16])-555
SP=collections.defaultdict(lambda:np.full((375,4),np.nan,np.float32))
for ts,*v in con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts>='2024-10-01'"):
    m=mi(ts)
    if 0<=m<375: SP[ts[:10]][m]=v
np.savez(f"{OUT}/spot_all.npz",d=sorted(SP),s=np.array([SP[d] for d in sorted(SP)]))
FE=[e for (e,) in con.execute("select distinct expiry from bars where kind='fut'")]; FE.sort()
for e in sorted({e for d,e in EXP.items() if '2024-11-14'<=d<'2026-10-17'}):
    O=collections.defaultdict(dict)
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c,v from bars where kind='opt' and expiry=? and interval='1minute'",(e,)):
        d=ts[:10]; m=mi(ts)
        if EXP.get(d)!=e or not 0<=m<375 or d>='2026-10-17': continue
        q=O[d].get((k,r[0]))
        if q is None: q=O[d][(k,r[0])]=np.full((375,5),np.nan,np.float32)
        q[m]=v
    for d,o in O.items():
        fu=np.full((375,2),np.nan); f=[x for x in FE if x>=d]
        if f:
            for ts,h,l,c,v in con.execute("select ts,h,l,c,v from bars where kind='fut' and expiry=? and strike=0 and right='' and interval='1minute' and ts between ? and ?",(f[0],d+" 09:15",d+" 15:30")):
                m=mi(ts)
                if 0<=m<375: fu[m]=((h+l+c)/3,v)
        np.savez(f"{OUT}/{d}.npz",k=[f"{int(k)}{r}" for k,r in o],o=np.array(list(o.values())),sp=SP[d],fut=fu,exp=e)
print(len(os.listdir(OUT)))
