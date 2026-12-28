"""The same figures at the moments that matter: December purchases of 195E (levels) and every minute in which the live pair held a trade (all 46 days)."""
from f0 import *
import sys,time,csv,pickle,collections
T0=time.time(); LIM=float(sys.argv[1]); H=(90,300,600,1200); PX="D:/ApexOptions/research/books25dec/px/"
E=collections.defaultdict(set)
with open("D:/ApexOptions/docs/195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv",encoding="utf-8-sig",newline="") as f:
    for r in csv.DictReader(f): E[r["session"]].add((r["key"],r["level_epoch"]))
TR=collections.defaultdict(list)
for t in pickle.load(open("../20_work/trades.pkl","rb")):
    if t["book"] in ("apex_edge","spot_orb45") and not t["gap"]: TR[t["day"]].append(t)
def ff(x):
    ok=np.isfinite(x); i=np.where(ok,np.arange(len(x)),-1); np.maximum.accumulate(i,out=i); return np.where(i>=0,x[np.maximum(i,0)],np.nan),np.where(i>=0,np.arange(len(x))-i,1e9)
def a30(p,s):
    av=min(30,(s-900)//60)
    if av<5: return np.nan
    m=p[s-60*np.arange(av+1)]; return np.abs(np.diff(m)).mean()
def ud(p,g,s0,s):          # from the price at second s0, over the seconds after s
    out=[]
    for h in H: w=p[s+1:s+h+1]; ok=s+h<21600+900 and g[s+1:s+h+1].max()<=30; out+= [w.max()-p[s0],p[s0]-w.min()] if ok else [np.nan,np.nan]
    return out
for path in sorted(glob.glob(PX+"2026-*.npz")):
    day=path[-14:-4]; out=f"use/{day}.npz"
    if os.path.exists(out): continue
    if time.time()-T0>LIM: print("time",day); break
    lev=sorted(E[day]) if day>="2026-12-01" else []; z=np.load(path); K=list(map(str,z["keys"])); A=z["a"].astype(np.float32); G=z["age"]; base=int(z["base"]); S={}
    def ser(k):
        if k not in S:
            j=K.index(k); b,a,l=(A[j,:,q].astype(float) for q in (1,3,0)); fresh=G[j]==0
            S[k]=ff(np.where(fresh&(l>0),l,np.nan)) if k=="NIFTY|SPOT" else ff(np.where(fresh&(b>0)&(a>=b)&(a-b<=np.maximum(.05*b,.5)),(a+b)/2,np.nan))
        return S[k]
    L=[];M=[]
    for k,t in lev:
        s=int(float(t))-base; p,g=ser(k); s0=s-1; L.append([K.index(k),float(t)-base,p[s0],a30(p,s0),g[s0],*ud(p,g,s0,s)])
    for n,t in enumerate(TR[day]):
        if t["key"] not in K: continue
        s=int(t["t_in"])-base; e=int(t["t_out"]-base) if t["t_out"] else int(s+t["hold_s"]); p,g=ser(t["key"]); q,gq=ser("NIFTY|SPOT")
        for i,x in enumerate(range(s,max(e,s+1),60)):
            M.append([n,t["book"]=="apex_edge",t["dir"],t["expiry"]==day,i,x-900,t["entry"],p[x],a30(p,x),g[x],*ud(p,g,x,x),q[x],a30(q,x),gq[x],*ud(q,gq,x,x)])
    np.savez_compressed(out,lev=np.array(L,float) if L else np.zeros((0,13)),keys=np.array(K),held=np.array(M,float) if M else np.zeros((0,29)),trades=len(TR[day])); print(day,"levels",len(L),"trades",len(TR[day]),"held minutes",len(M),"%.0fs"%(time.time()-T0),flush=True)
