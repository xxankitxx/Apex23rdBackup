"""(a) the wrong opening price: plays the REAL council classes over the recorded seconds (apex.fastlab, cache only, nothing written to data/)
LIVE  = before the first true option-pair forward the row holds the index price, as the engine does today
CLEAN = those rows are empty (the fix)   RE = CLEAN, and LIVE+restart = the book is made new at the day's real restart time.  usage: opens.py seconds"""
import os,sys,time,pickle
os.environ["APEX_PORT"]="9740"; sys.path[:0]=[r"D:\ApexOptions",r"D:\ApexOptions\research\books25dec"]
import numpy as np, importlib, bench as B
from apex import fastlab as FL
FL._sig=lambda d:None                      # never rebuild or write a cache file
RESTART={"2026-12-03":["11:33:40"],"2026-12-09":["11:22:10"],"2026-12-16":["12:18:30","13:40:58"],"2026-12-24":["12:50:33"]}
EARLY=["ch_break","c20_9y"]     # wrong value can only matter in the first 50 minutes: real class, first 3,300 seconds
P=r"D:\ApexOptions\research\books25dec\agents\04_work\opens.pkl"
row=lambda s:int(s[:2])*3600+int(s[3:5])*60+int(s[6:])-33300
sys.path.insert(0,r"D:\ApexOptions\research\live24dec\agents\12_work"); import sec      # agent 12's fast Breakout walker (matches live exits, median gap 0.1)
from apex.engine.council import rev_fbreak,sq_expand
def noise(d,D,g,restarts=()):
    y=sec.Dy(d); out=[]
    fs=np.full(FL.N,np.nan); p=np.nan
    for i,x in enumerate(g):
        if x==x: p=x if p!=p else p+(x-p)/5.
        fs[i]=p if x==x else np.nan
    y.fs=fs; y.ff=FL._ffill0(fs); pr,pc=y.band["prof"],y.band["pc"]; cuts=[0]+list(restarts)+[FL.N]
    for a,b in zip(cuts,cuts[1:]):
        o=fs[a:][np.isfinite(fs[a:])][0]; y.up=max(o,pc)*(1+pr); y.dn=min(o,pc)*(1-pr); st=0; free=max([t["i_out"] for t in out],default=0)
        for m in range(5,345):
            i=60*(m+1)-1
            if not a<=i<b: continue
            f=fs[i] if fs[i]==fs[i] else y.ff[i]; z=1 if f>y.up[m] else -1 if f<y.dn[m] else 0
            if z and z!=st and i>=free+60 and not y.black[i]:
                side="CE" if z>0 else "PE"; j=y.pick(i,side)
                if j is not None:
                    e=y.leg(j,int(z<0))[3][i+1]; t=y.walk(j,side,i+1,e,1,0,0); out.append(dict(i_in=i+1,i_out=t["i_out"],t_in=FL.hm(i+1),side=side,K=float(y.K[j]),e=float(e),ret=float(t["ret"]),peak=float(t["peak"]),why=t["why"])); free=t["i_out"]
            st=z
    return out
def orb(fs):
    h,l=np.nanmax(fs[:900]),np.nanmin(fs[:900])
    for i in range(959,9000,60):
        if fs[i]>h: return (FL.hm(i),"PE",round(l),round(h))
        if fs[i]<l: return (FL.hm(i),"CE",round(l),round(h))
    return (None,None,round(l),round(h))
def fbrk(g,d):
    s=rev_fbreak.Strategy(); L=type("L",(),{})(); L.fwd=g; L.day=d; s._reset(L); ev=[]
    for r in range(FL.N):
        s.ev=None; s._row(r,L)
        if s.ev and s.T0<=r<s.T1: ev.append((FL.hm(r),s.ev[1],s.ev[2]))
    return ev
def sqx(g,d):
    s=sq_expand.Strategy(); L=type("L",(),{})(); L.fwd=g; L.day=d; L.dte0=False; L.T=np.arange(FL.N); s._reset(L); ev=[]
    for r in range(FL.N):
        s._tick(r,L); x=s._signal(r) if r>2700 else None
        if x: ev.append((FL.hm(r),str(x)[:40]))
    return ev,float(s.open)
if __name__=="__main__":
    R=pickle.load(open(P,"rb")) if os.path.exists(P) else {}; t0=time.time()
    for d in [x for x in B.days() if x in FL.days()][::-1]:
        if d in R: continue
        if time.time()-t0>float(sys.argv[1]): break
        D=FL.load_day(d); f=D["fwd"].astype(float); k=int(np.flatnonzero(np.isfinite(f))[0]); spot=B.day(d).spot; s0=float(spot[899]); r=dict(first=k,F=float(f[k]),spot0=s0,dte0=D["dte0"],fut0=float(D["fmid"][k]),F60=float(np.nanmedian(f[k:k+60])))
        fs=FL.ema(f,5.0); r["lo15"],r["hi15"]=float(np.nanmin(fs[:900])),float(np.nanmax(fs[:900]))
        if not D["dte0"]:
            L=FL.live_day(D)
            for v in("CLEAN","LIVE"):
                g=f.copy()
                if v=="LIVE": g[:max(k,1)]=s0   # at least the first row, as seen live
                L.fwd[:]=g; L.fwd_fresh[:]=np.isfinite(g)&~D["black"]
                gs=FL.ema(g,5.0); r[v,"orbfade"]=orb(gs); r[v,"rev_fbreak"]=fbrk(g,d); r[v,"sq_expand"]=sqx(g,d); r[v,"dy60"]=float(np.nansum((gs[60:960]-gs[:900])**2)/900)
                try:
                    r[v,"noise_brk"]=noise(d,D,g)
                    if d in RESTART: r[v+"+RE","noise_brk"]=noise(d,D,g,[row(x) for x in RESTART[d]])
                except Exception as e: r[v,"noise_brk"]=repr(e)
                n0=FL.N; FL.N=3300
                for b in EARLY: r[v,b]=FL.play(D,L,b)
                FL.N=n0
        R[d]=r; pickle.dump(R,open(P,"wb")); print(d,"expiry" if D["dte0"] else "",k,round(s0,1),round(r["F"],1),round(time.time()-t0),flush=True)
    print(len(R),"days done")
