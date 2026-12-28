"""the same five ideas on the live trades, real per-second bid/ask (data/research/fastlab, read only; 24 Dec from today.npz). Buy at the ask 1 s after, sell at the bid 1 s after, 0.29 % charges.
Stop/target are watched on the mid. Random entries: five per trade, same day, side, distance from the money, exits."""
import csv,json,os,ctypes,zlib,datetime,numpy as np
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
W=os.path.dirname(os.path.abspath(__file__)); C=r"D:\ApexOptions\data\research\fastlab"; END=20700
def ff(a):
    ok=np.isfinite(a); ix=np.where(ok,np.arange(len(a)),0); np.maximum.accumulate(ix,out=ix); r=a[ix].astype(float); r[~np.maximum.accumulate(ok)]=np.nan; return r
T=[r for r in csv.DictReader(open(os.path.join(W,"live.csv"))) if r["day"]>="2026-11-09"]; out=[]; miss=[]
def walk(bid,ask,mid,i,cut=None):
    """i = decision second"""
    e=ask[i+1]; ref=mid[i+1]; end=min(i+1+1800,END-1)
    if not e>0: return None
    g=100*(mid[i+1:end+1]/ref-1); z=np.flatnonzero((g<=-10)|(g>=20)); why="TIME"; t=end
    if len(z): t=i+1+z[0]; why="STOP" if g[z[0]]<0 else "TARGET"
    if cut is not None and cut<t: t=cut; why="CUT"
    q=min(t+1,len(bid)-1); return 100*(bid[q]/e-1)-.29,t,why
def one(sp,bid,ask,mid,i,d,org,de,rg,exp,rec=False):
    b=walk(bid,ask,mid,i)
    if b is None or not np.isfinite(b[0]): return None
    ret,t,why=b; r=dict(i=i,ret=ret,why=why,hold=t-i-1); s=mid[i+1:t+1]; r["best"]=100*(np.nanmax(s)/mid[i+1]-1)
    m=i//60; c=[mid[q*60+59] for q in range(max(0,m-10),m)]; c=[x for x in c if x==x]; r["paidpct"]=100*(ask[i+1]/np.mean(c)-1) if len(c)>=5 else None; r["paid"]=r["paidpct"]>0 if c and len(c)>=5 else None
    a=max(0,i-2700); w=sp[a:i+1]; j=a+int(np.nanargmin(w) if d>0 else np.nanargmax(w)); 
    if rec:
        z=np.flatnonzero((w-org)*d<=.5); j=a+int(z[0] if len(z) else np.nanargmin(abs(w-org)))
    r["open5"]=bool(j<300)
    if not exp:
        px=sp[i]-d*(.618*rg-de); ne=sp[i]+d*de; q=None
        for u in range(i,min(i+900,19800)):
            if (sp[u]-ne)*d>0: break
            if (sp[u]-px)*d<=0: q=u; break
        x=walk(bid,ask,mid,q) if q is not None else None; r["deep"]=x[0] if x else None
        vl=sp[i]-d*(.80*rg-de); z=np.flatnonzero((sp[i+1:t]-vl)*d<0); r["spenthit"]=bool(len(z)); r["spent"]=walk(bid,ask,mid,i,i+1+int(z[0]))[0] if len(z) else ret
    r["again"]=None
    if why=="STOP":
        for u in range(t+1,min(i+1+1800,19800)):
            if (sp[u]-org)*d<0: break
            if (sp[u]-sp[i])*d>=0:
                x=walk(bid,ask,mid,u); r["again"]=x[0] if x else None; break
    return r
for day in sorted({t["day"] for t in T}):
    p=os.path.join(C,day+".npz"); td=day=="2026-12-24"
    if td: Z=np.load(os.path.join(W,"today.npz")); sp=ff(Z["L"][:,0])
    elif not os.path.exists(p): miss.append(day); continue
    else:
        Z=np.load(p,allow_pickle=True); K=Z["K"]; O=Z["opt"]; sp=ff(Z["sis"][:,2])
        rp=r"D:\ApexOptions\research\reprice7dec\out\spot_%s.npz"%day
        if np.isfinite(sp).mean()<.8 and os.path.exists(rp): sp=ff(np.load(rp)["spot"].astype(float))[:22501]
        if np.isfinite(sp).mean()<.8: miss.append(day+" no spot"); sp=ff(Z["fwd"])
    sp[~np.isfinite(sp)]=sp[np.isfinite(sp)][0]
    if len(sp)<22501: sp=np.r_[sp,np.full(22501-len(sp),np.nan)]
    t0=datetime.datetime.fromisoformat(day+"T09:15:00").timestamp()
    for n,t in enumerate([t for t in T if t["day"]==day]):
        d=1 if t["side"]=="CE" else -1; k=float(t["key"].split("|")[3]); exp=t["dte"]=="0"; i=int(float(t["t_in"])-t0)-1
        def q(k):
            if td:
                c={(25500.,"PE"):3,(25400.,"PE"):4,(25350.,"CE"):5}.get((k,t["side"]))
                if c is None: return None
                b,a=ff(Z["B"][:,c]),ff(Z["A"][:,c]); pad=np.full(22501-len(b),np.nan); b,a=np.r_[b,pad],np.r_[a,pad]
            else:
                j=np.flatnonzero(K==k)
                if not len(j): return None
                b,a=ff(O[:,j[0],0 if d>0 else 1,0]),ff(O[:,j[0],0 if d>0 else 1,1])
            return b,a,(a+b)/2
        x=q(k)
        if x is None: miss.append(day+" "+t["time_in"]); continue
        a=max(0,i-2700); w=sp[a:i+1]; org=float(np.nanmin(w) if d>0 else np.nanmax(w)); ext=float(np.nanmax(w) if d>0 else np.nanmin(w)); rg=abs(ext-org); de=(ext-sp[i])*d
        rec=bool(t["rng"])
        if rec: rg=float(t["rng"]); de=float(t["f"])*rg; org=sp[i]-d*(rg-de)
        r=one(sp,*x,i,d,org,de,rg,exp,rec)
        if r is None: miss.append(day+" "+t["time_in"]+" price"); continue
        r.update(day=day,kind="real",exp=exp,rr=t["side"],jret=float(t["ret"]),jwhy=t["reason"].split(" ")[0],time=t["time_in"],rng=rg,jrng=t["rng"],f=de/rg if rg else None); out.append(r)
        if td: continue
        rg_=np.random.default_rng(zlib.crc32((day+str(n)).encode())); off=k-sp[i]; ds=org-sp[i]
        for j in rg_.integers(600,19799,5):
            j=int(j); x=q(50.*round((sp[j]+off)/50))
            if x is None: continue
            r=one(sp,*x,j,d,sp[j]+ds,de,rg,exp)
            if r: r.update(day=day,kind="rand",exp=exp,rr=t["side"]); out.append(r)
with open(os.path.join(W,"live_out.jsonl"),"w") as f:
    for r in out: f.write(json.dumps({k:(float(v) if isinstance(v,np.floating) else bool(v) if isinstance(v,np.bool_) else int(v) if isinstance(v,np.integer) else v) for k,v in r.items()})+"\n")
R=[r for r in out if r["kind"]=="real"]; print(len(T),len(R),"missing",miss); print("journal vs walk mean",np.mean([r["jret"] for r in R]),np.mean([r["ret"] for r in R]),"corr",np.corrcoef([r["jret"] for r in R],[r["ret"] for r in R])[0,1],"same kind of exit",sum(r["jwhy"]==r["why"] for r in R))
