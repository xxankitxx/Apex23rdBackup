"""Agent 12: the exit ideas per second on the recorded non-expiry sessions, own walker (faster than the real class), and on the live entries themselves."""
import os,sys,json,pickle,time
os.environ["APEX_PORT"]="9620"; sys.path.insert(0,r"D:\ApexOptions")
import numpy as np
from apex import fastlab as FL
from apex.engine.council import noise_brk as NB
from apex.engine.council.thr_d1 import days_to_expiry
W="D:/ApexOptions/research/live24dec/agents/12_work/"; N=FL.N
RULE={"BASE":(1,0,0),"E1":(0,0,0),"E2":(1,1,0),"E3":(0,1,0),"E4":(0,0,1)}
class Dy:
    def __init__(s,d):
        s.D=D=FL.load_day(d); s.ok=D is not None and days_to_expiry(d,D["expiry"])>=1
        if not s.ok: return
        s.f=D["fwd"].astype(float); b,_=NB.band_for(d); s.band=b
        fs=np.full(N,np.nan); p=np.nan
        for i,x in enumerate(s.f):
            if x==x: p=x if p!=p else p+(x-p)/5.
            fs[i]=p if x==x else np.nan
        s.fs=fs; s.K=D["K"].astype(float); s.black=np.asarray(D.get("black",np.zeros(N,bool)),bool); s.c={}
        ff=FL._ffill0(fs); s.avg=np.nancumsum(fs)/np.maximum(1,np.cumsum(np.isfinite(fs)))
        o=fs[np.isfinite(fs)][0]; pr,pc=b["prof"],b["pc"]; s.up=max(o,pc)*(1+pr); s.dn=min(o,pc)*(1-pr); s.ff=ff
    def leg(s,j,c):
        if (j,c) not in s.c:
            q=s.D["opt"][:,j,c].astype(float); bid,ask=q[:,0],q[:,1]
            with np.errstate(all="ignore"):
                iv=FL._ffill0(FL.iv_of(s.f,s.K[j],s.D["T"],.5*(bid+ask),c==0)); dl=np.abs(FL.greeks(s.f,s.K[j],s.D["T"],np.where(np.isfinite(iv),iv,.15),c==0)[0])
            s.c[(j,c)]=(bid,FL._ffill0(bid),ask,FL._ffill0(ask),dl)
        return s.c[(j,c)]
    def pick(s,i,side):
        c=side=="PE"; k0=round(s.ff[i]/50)*50; best=(9,None)
        for j in np.flatnonzero(np.abs(s.K-k0)<=150):
            bid,_,_,af,dl=s.leg(int(j),int(c))
            if np.isfinite(bid[max(0,i-5):i+1]).any() and af[i]>0 and dl[i]>=.52: best=min(best,(abs(dl[i]-.6),int(j)))
        return best[1]
    def walk(s,j,side,a,e,stall,back,paper):
        bid,bf,_,_,dl=s.leg(j,int(side=="PE")); sg=1 if side=="CE" else -1; best=None; pk=bf[a] if bf[a]==bf[a] else e; pi=a; ef=0.; why=None
        for i in range(a+1,N-2):
            b=bf[i]; f=s.fs[i]; m=(i+1)//60-1
            if b!=b: b=e
            if b>pk: pk,pi=b,i
            g=pk/e-1; close=(i+1)%60==0 and f==f and m<=344
            if i>=365*60: why="FLAT"; break
            if b<=e*.85: why="SL"; break
            if paper:
                if close and ((f<max(s.up[m],s.avg[i])) if sg>0 else (f>min(s.dn[m],s.avg[i]))): why="BACK"; break
                continue
            if g>=.08:
                fl=.02
                if stall and i-pi>=120: fl=max(.02,.55*g)
                elif g>=.5: fl=.7*g
                elif g>=.25: fl=max(.02,g*(.45+.25*(g-.25)/.25))
                ef=max(ef,fl)
                if b<=e*(1+ef): why="STALL" if stall and i-pi>=120 else "LOCK"; break
            if f==f:
                best=sg*f if best is None else max(best,sg*f)
                if best-sg*f>=40*min(1,max(.8,dl[a]/dl[i] if dl[i]>0 else 1)): why="TRAIL"; break
            if i-a>=5400: why="TIME"; break
            if back and close and ((f<s.up[m]) if sg>0 else (f>s.dn[m])): why="BACK"; break
        x=i+1
        while x<N-1 and bid[x]!=bid[x]: x+=1
        px=bid[x] if bid[x]==bid[x] else bf[x]
        return dict(i_out=x,ret=100*(px/e-1),why=why,peak=100*(pk/e-1))
    def book(s,d,r):
        out=[];free=0;st=0
        for m in range(5,345):
            i=60*(m+1)-1; f=s.fs[i]
            if f!=f: f=s.ff[i]
            z=1 if f>s.up[m] else -1 if f<s.dn[m] else 0
            if z and z!=st and i>=free+60 and not s.black[i]:
                side="CE" if z>0 else "PE"; j=s.pick(i,side)
                if j is not None:
                    a=i+1; e=s.leg(j,int(z<0))[3][a]; t=s.walk(j,side,a,e,*r); out.append(dict(t,day=d,i_in=a,side=side,K=s.K[j],e=e)); free=t["i_out"]
            st=z
        return out
if __name__=="__main__":
    P=W+"sec.pkl"; R=pickle.load(open(P,"rb")) if os.path.exists(P) else {}; T=json.load(open(W+"trades.json")); t0=time.time()
    for d in FL.days():
        if d in R: continue
        if time.time()-t0>float(sys.argv[1]): break
        s=Dy(d)
        if not s.ok: R[d]=None; print(d,"expiry or no data"); continue
        R[d]={n:s.book(d,r) for n,r in RULE.items()}; L=[]
        for t in T:
            if t["day"]!=d: continue
            j=int(np.argmin(np.abs(s.K-t["strike"]))); a=int(round(t["t_in"]-s.D["t_open"]))
            L.append(dict(day=d,time=t["time_in"],side=t["rr"],real=t["ret_pct"],real_why=t["reason"],**{n:s.walk(j,t["rr"],a,t["entry"],*r) for n,r in RULE.items()}))
        R[d]["live"]=L
        print(d,[(FL.hm(t["i_in"]),round(t["ret"],1),t["why"]) for t in R[d]["BASE"]],"LIVE",[(x["real"],round(x["BASE"]["ret"],1)) for x in L],round(time.time()-t0),flush=True)
    pickle.dump(R,open(P,"wb"))
