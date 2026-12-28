"""five fixed ideas (IDEAS_FIXED.txt) on two earlier years. Trades: live23dec/M/out2/hist.jsonl (path order). Resumable, stops itself after ~55 s."""
import sys,os,json,time,zlib; T0=time.time(); LIM=float(os.environ.get("LIM","55"))
M=r"D:\ApexOptions\research\live23dec\M"; W=os.path.dirname(os.path.abspath(__file__))
import ctypes,sqlite3,glob,types,numpy as np,pyarrow.parquet as pq
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
SRC=open(os.path.join(M,"sim.py"),encoding="utf-8").read()
def grab(n): i=SRC.index("def "+n+"("); j=SRC.find("\n\n\n",i); return SRC[i:j]
sim=types.ModuleType("sim"); sim.np=np; sim.N=22501; sim.NB=NB=375; sim.END=345*60
for n in ("ff","rebuild","leave"): exec(grab(n),sim.__dict__)
A=open(os.path.join(M,"idx_error.py"),encoding="utf-8").read(); i=A.index("def anchored"); exec(A[i:A.index("if __name__")],sim.__dict__)
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
def bars(day,exp,k,r,kind="opt"):
    a=np.full((4,NB),np.nan)
    for ts,*v in con.execute("select ts,o,h,l,c from bars where kind=? and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(kind,exp,k,r,day+" 09:15",day+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: a[:,m]=v
    c=sim.ff(a[3]); g=~np.isfinite(a[0])
    for q in range(3): a[q,g]=c[g]
    a[3]=c; return a
class S:
    def __init__(s,day,exp):
        s.day,s.exp=day,exp; T=pq.read_table(sorted(glob.glob(os.path.join(r"D:\ApexOptions\data\research\hist1s",f"fut_*_x_0_{day}.parquet")))[0],columns=["datetime","close"])
        q=T["datetime"].combine_chunks(); q=q.chunk(0) if hasattr(q,"chunk") else q; u=np.frombuffer(q.buffers()[2],np.uint8)[:19*len(q)].reshape(-1,19).astype(int)-48
        i=(u[:,11]*10+u[:,12])*3600+(u[:,14]*10+u[:,15])*60+u[:,17]*10+u[:,18]-33300; q=T["close"].combine_chunks(); q=q.chunk(0) if hasattr(q,"chunk") else q; c=np.array(np.frombuffer(q.buffers()[1],np.float64)[q.offset:q.offset+len(q)])
        a=np.full(sim.N,np.nan); ok=(i>=0)&(i<sim.N); a[i[ok]]=c[ok]; fs=sim.ff(a); fs[:60]=np.where(np.isfinite(fs[:60]),fs[:60],fs[np.isfinite(fs)][0])
        s.spot=sim.anchored(fs,bars(day,"",0,"","spot")); s.P,s.lo,s.hi=s.P_(),{},{}
    def P_(s):
        class D(dict):
            def __missing__(d,k): s.get(k); return d[k]
        return D()
    def get(s,k):
        o,h,l,c=bars(s.day,s.exp,k[0],"call" if k[1]=="CE" else "put"); q=s.spot[:NB*60].reshape(NB,60)
        x=(q[:,0]-k[0])/150.; d=1/(1+np.exp(-1.7*x)); d=d if k[1]=="CE" else d-1
        s.P[k]=sim.rebuild(o,h,l,c,q,d).ravel(); s.lo[k]=l; s.hi[k]=h
END=sim.END
def base(s,k,i0,d):
    s.P[k]; return sim.leave(s,"apex_edge",k,i0,float(s.P[k][i0]),d,None,"path")
def one(s,k,i,d,lv,exp):
    """i trigger second, lv (origin, f, rng). all five"""
    sp=s.spot; P=s.P[k]; i0=i+1; e=float(P[i0]); t,x,w=base(s,k,i0,d); r=dict(ret=100*(x/e-1),why=w,i=i,o=int(t),hold=int(t)-i0)
    seg=P[i0:t+1]; r["best"]=100*(float(seg.max())/e-1); r["worst"]=100*(float(seg.min())/e-1)
    m=i//60; c=[P[q*60+59] for q in range(max(0,m-10),m)]; r["paid"]=bool(e>np.mean(c)) if len(c)>=5 else None; r["paidpct"]=100*(e/np.mean(c)-1) if c else None
    a=max(0,i-2700); b=sp[a:i+1]; j=a+int(np.argmin(b) if d>0 else np.argmax(b)); r["open5"]=bool(j<300)
    org,dist_ext,rng=lv
    if not exp:
        # 3 deeper
        px=sp[i]-d*(.618*rng-dist_ext); ne=sp[i]+d*dist_ext; q=None
        for u in range(i,min(i+900,330*60)):
            if (sp[u]-ne)*d>0: break
            if (sp[u]-px)*d<=0: q=u; break
        if q is not None: t3,x3,w3=base(s,k,q+1,d); r["deep"]=100*(x3/float(P[q+1])-1)
        else: r["deep"]=None
        # 4 spent
        vl=sp[i]-d*(.80*rng-dist_ext); z=np.flatnonzero((sp[i0:t]-vl)*d<0); r["spent"]=100*(float(P[i0+z[0]+1])/e-1) if len(z) else r["ret"]
        r["spenthit"]=bool(len(z))
    # 5 reclaim
    r["again"]=None
    if w=="STOP":
        for u in range(t+1,min(i0+1800,330*60)):
            if (sp[u]-org)*d<0: break
            if (sp[u]-sp[i])*d>=0:
                t5,x5,w5=base(s,k,u+1,d); r["again"]=100*(x5/float(P[u+1])-1); break
    return r
if __name__=="__main__":
    out=os.path.join(W,"hist_out.jsonl"); done={json.loads(l)["day"] for l in open(out)} if os.path.exists(out) else set()
    H=[json.loads(l) for l in open(os.path.join(M,"out2","hist.jsonl"))]; H=[h for h in H if not h.get("skip") and h["day"]>="2024-11-14" and h["day"]<"2026-10-17"]
    print("days",len(H),"trades",sum(len(h["apex_edge:path"]) for h in H),"load",round(time.time()-T0,1)); f=open(out,"a"); n=0
    for h in H:
        if h["day"] in done or not h["apex_edge:path"]: continue
        if time.time()-T0>LIM: break
        s=S(h["day"],h["exp"])
        rng_=np.random.default_rng(zlib.crc32(h["day"].encode())); exp=s.exp==h["day"]; sp=s.spot
        for t in h["apex_edge:path"]:
            i=t["i"]; d=1 if t["rr"]=="CE" else -1; k=(t["K"],t["rr"]); a=max(0,i-2700); b=sp[a:i+1]
            org=float(b.min() if d>0 else b.max()); ext=float(b.max() if d>0 else b.min()); rg=abs(ext-org); de=(ext-sp[i])*d
            r=one(s,k,i,d,(org,de,rg),exp); r.update(day=h["day"],kind="real",rr=t["rr"],exp=exp,rng=rg,f=de/rg if rg else None,chk=t["ret"]); f.write(json.dumps(r)+"\n")
            off=(k[0]-sp[i]); ds=(org-sp[i])
            for j in rng_.integers(600,330*60-1,5):
                j=int(j); kk=(50*round((sp[j]+off)/50),t["rr"])
                if not np.isfinite(s.P[kk][j+1]) or not s.P[kk][j+1]>5: continue
                r=one(s,kk,j,d,(sp[j]+ds,de,rg),exp); r.update(day=h["day"],kind="rand",rr=t["rr"],exp=exp); f.write(json.dumps(r)+"\n")
        n+=1
    f.close(); print("did",n,"total",len(done)+n,round(time.time()-T0,1))
