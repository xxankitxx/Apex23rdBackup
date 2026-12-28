# What the visits are worth in money. Fixed before any result: the bounce is bought at every visit (call at support, put at resistance), at the money, nearest expiry,
# at the open of the minute after the visit; sold at the open of the minute after the race is decided (held, broken, or 60 minutes). Real option minute bars, 14 Nov 2024 to 16 Oct 2026,
# less 0.51 % a trade (spread and charges, as docs/187). Second: the score's readings of 1 point or more, bought that way for 10 and 30 minutes.   money.py <folder> <first> <last> <out>
from stats16 import *
import sqlite3,time
S,lo,hi,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; t0=time.time(); COST=.51
(A,C),_,(P,PC),D=tables(S,"r"); con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries"))
hi=min(hi,len(D)); c=lambda n:A[:,C.index(n)]; p=lambda n:P[:,PC.index(n)]; q=lambda x:np.nan_to_num(p(x)); bal=.045*(q("Ds")*q("Ss")-q("Dr")*q("Sr")); T_=[]; Q_=[]; miss=0
for i in range(lo,hi):
    d=D[i]; e=EXP.get(d)
    if e is None: continue
    ks={}
    def opt(k,r):
        global miss
        if (k,r) not in ks:
            a=np.full(376,np.nan); b=np.full(376,np.nan)
            for ts,o,cl in con.execute("select ts,o,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(e,float(k),r,d+" 09:15",d+" 15:30")):
                m=int(ts[11:13])*60+int(ts[14:16])-555
                if 0<=m<375: a[m]=o; b[m]=cl
            if np.isfinite(a).sum()<150: ks[(k,r)]=None; miss+=1
            else:
                for m in range(1,376):
                    if not np.isfinite(b[m]): b[m]=b[m-1]
                    if not np.isfinite(a[m]): a[m]=b[m-1]
                ks[(k,r)]=a
        return ks[(k,r)]
    def buy(px,k,side,x):
        o=opt(round(px/50)*50,"call" if side>0 else "put")
        return (np.nan,np.nan) if o is None or not o[k+1]>5 or not np.isfinite(o[x+1]) else (100*(o[x+1]/o[k+1]-1)-COST,o[k+1])
    j=np.flatnonzero(A[:,0]==i)
    for r in j: k,x=int(c("k")[r]),int(c("r")[r]); T_.append((r,)+buy(float(c("c0")[r]),k,int(c("side")[r]),max(x,k+1)))
    for r in np.flatnonzero((P[:,0]==i)&(abs(bal)>=1)): t=int(p("t")[r]); w=buy(float(p("px")[r]),t,1 if bal[r]>0 else -1,t+10)+buy(float(p("px")[r]),t,1 if bal[r]>0 else -1,t+30); Q_.append((r,)+w)
np.savez_compressed(out,T=np.array(T_,float),Q=np.array(Q_,float).reshape(len(Q_),5)); print(D[lo],"to",D[hi-1],"visits",len(T_),"priced",int(np.isfinite(np.array(T_)[:,1]).sum()),"readings",len(Q_),"strikes without bars",miss,round(time.time()-t0,1),"s",flush=True)
