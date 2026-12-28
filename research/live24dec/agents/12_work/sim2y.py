"""Agent 12: four exit ideas on two years of real one-minute option bars. See IDEAS_WRITTEN_BEFORE.md."""
import sqlite3,sys,pickle,numpy as np,time
sys.path.insert(0,r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0,r"D:\ApexOptions")
import h4
HALF=.0011; CH=.29; NB=375; FL_=365; t00=time.time()
W="D:/ApexOptions/research/live24dec/agents/12_work/"
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro",uri=True)
ALL=[D for D in h4.load() if D["day"]<"2026-10-19"]
def ffill(a):
    i=np.where(np.isfinite(a),np.arange(len(a)),0); np.maximum.accumulate(i,out=i); return a[i]
def opts(d,ex):
    O={}
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(ex,d+" 09:15",d+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((float(k),"CE" if r=="call" else "PE"),np.full((NB,4),np.nan))[m]=v
    for a in O.values():
        c=ffill(a[:,3])
        for q in range(3): a[:,q]=np.where(np.isfinite(a[:,q]),a[:,q],c)
        a[:,3]=c
    return O
def pick(D,O,b,side):
    F=D["c"][b]-D["basis"]
    ks=[k for k,r in O if r==side and (k<=F-3 if side=="CE" else k>=F+3)]
    return (max(ks) if side=="CE" else min(ks)) if ks else None
def walk(D,O,b,side,up,dn,avg,stall,back,paper):
    e0=b+1
    if e0>=FL_-1: return None
    K=pick(D,O,b,side)
    if K is None: return None
    A=O[(K,side)]
    if not A[e0,0]>1: return None
    e=A[e0,0]*(1+HALF); sg=1 if side=="CE" else -1; c=D["c"]; best=sg*c[b]; pk=e; pi=e0; last=FL_ if paper else min(FL_,e0+90)
    xp=None; ef=0.
    for i in range(e0,last+1):
        o,h,l,cl=A[i]; g=pk/e-1
        if not cl>0: return None
        if l<=e*.85: xp,why=(min(e*.85,o) if i>e0 else e*.85),"SL"; break
        if not paper and g>=.08:
            f=.02
            if stall and i-pi>=2: f=max(.02,.55*g)
            elif g>=.5: f=.7*g
            elif g>=.25: f=max(.02,g*(.45+.25*(g-.25)/.25))
            ef=max(ef,f)
            if l<=e*(1+ef): xp,why=(min(e*(1+ef),o) if i>e0 else e*(1+ef)),("STALL" if stall and i-pi>=2 else "LOCK"); break
        if h>pk: pk,pi=h,i
        best=max(best,sg*c[i])
        if paper:
            if (c[i]<max(up[i],avg[i])) if sg>0 else (c[i]>min(dn[i],avg[i])): xp,why=cl,"BACK"; break
        else:
            if best-sg*c[i]>=40: xp,why=cl,"TRAIL"; break
            if back and ((c[i]<up[i]) if sg>0 else (c[i]>dn[i])): xp,why=cl,"BACK"; break
        if i==last: xp,why=cl,"TIME"
    return dict(day=D["day"],b_in=e0,b_out=i,side=side,K=K,e=e,ret=100*(xp*(1-HALF)/e-1)-CH,why=why,peak=100*(pk/e-1))
RULE={"BASE":(1,0,0),"E1":(0,0,0),"E2":(1,1,0),"E3":(0,1,0),"E4":(0,0,1)}
rng=np.random.default_rng(12); R={k:{} for k in RULE}; C={k:{} for k in RULE}
if __name__=="__main__":
    for n,D in enumerate(ALL):
        d=D["day"]
        if n<14 or D["dte0"] or d<"2024-11-14": continue
        O=opts(d,D["expiry"]); O={k:a for k,a in O.items() if np.isfinite(a[:,3]).sum()>200}
        if len(O)<4: continue
        prof=np.mean([np.abs(p["c"]/p["o"][0]-1) for p in ALL[n-14:n]],0); pc=ALL[n-1]["c"][-1]; o,c=D["o"][0],D["c"]
        up=max(o,pc)*(1+prof); dn=min(o,pc)*(1-prof); v=np.maximum(D["v"],1e-9); avg=np.cumsum((D["h"]+D["l"]+c)/3*v)/np.cumsum(v)
        sig=[];st=0
        for b in range(5,345):
            s=1 if c[b]>up[b] else -1 if c[b]<dn[b] else 0
            if s and s!=st: sig.append((b,"CE" if s>0 else "PE"))
            st=s
        for nm,r in RULE.items():
            out=[];free=1;co=[]
            for b,side in sig:
                if b<free: continue
                t=walk(D,O,b,side,up,dn,avg,*r)
                if t is None: continue
                out.append(t); free=t["b_out"]+1; H=t["b_out"]-t["b_in"]; q=[]
                for m in rng.integers(6,max(7,min(346,FL_-H)),20):
                    K=pick(D,O,m-1,side)
                    if K is not None and O[(K,side)][m,0]>1: a=O[(K,side)]; q.append(100*(a[min(m+H,FL_),3]*(1-HALF)/(a[m,0]*(1+HALF))-1)-CH)
                t["ctl"]=float(np.mean(q)) if q else np.nan
            R[nm][d]=out
    pickle.dump(R,open(W+"r2y.pkl","wb")); print("days",len(R["BASE"]),"secs",time.time()-t00)
