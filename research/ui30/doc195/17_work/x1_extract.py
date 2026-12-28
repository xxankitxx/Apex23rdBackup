"""One row for every moment and option: price, recent movement six ways, how far the price got up and down in the next 90 s, 5, 10, 20 minutes.
Reads the recorded option chain (all strikes, one row a second) and the index. No result of any trade is read."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,sys,time,math,glob,datetime as dt
R="D:/ApexOptions/research/"; H=(90,300,600,1200); OFF=(-50,0,50,100,150); N=22501; T0=time.time(); LIM=float(sys.argv[1]) if len(sys.argv)>1 else 45
Phi=lambda x: 0.5*math.erfc(-x/math.sqrt(2)); phi=lambda x: math.exp(-x*x/2)/math.sqrt(2*math.pi)
def black(F,K,T,v,c):
    d1=(math.log(F/K)+v*v*T/2)/(v*math.sqrt(T)); d2=d1-v*math.sqrt(T); return (F*Phi(d1)-K*Phi(d2)) if c else (K*Phi(-d2)-F*Phi(-d1))
def iv(F,K,T,p,c):
    if not p>max(0,(F-K) if c else (K-F))+.01: return float("nan")
    a,b=.01,3.
    if black(F,K,T,b,c)<p: return float("nan")
    for _ in range(45):
        m=(a+b)/2
        if black(F,K,T,m,c)<p: a=m
        else: b=m
    return (a+b)/2
def ffill(x):
    ok=np.isfinite(x); i=np.where(ok,np.arange(len(x)),-1); np.maximum.accumulate(i,out=i); y=np.where(i>=0,x[np.maximum(i,0)],np.nan); age=np.where(i>=0,np.arange(len(x))-i,1e9)
    if ok.any(): f=np.argmax(ok); y[:f]=x[f]
    return y,age
def moves(p,s):
    """Six measures of recent movement in points per root-minute; p: one price a second."""
    av=min(30,s//60); out=[]
    m=p[s-60*np.arange(av+1)]; ch=np.abs(np.diff(m))
    for w in (5,15,30): out.append(ch[:min(w,av)].mean()/0.7979)
    for w in (5,15,30): k=min(w,av); q=p[s-60*k:s+1]; out.append((q.max()-q.min())/(1.5958*math.sqrt(k)))
    return out
def reach(p,s,age):
    """(highest - start) and (start - lowest) for each window; nan if a hole over 30 s."""
    u=[];d=[]; w=p[s+1:s+H[-1]+1]; a=age[s+1:s+H[-1]+1]; M=np.maximum.accumulate(w); L=np.minimum.accumulate(w); G=np.maximum.accumulate(a)
    for h in H:
        bad=len(w)<h or G[h-1]>30; u.append(np.nan if bad else M[h-1]-p[s]); d.append(np.nan if bad else p[s]-L[h-1])
    return u+d
days=[p[-14:-4] for p in sorted(glob.glob(R+"itm5dec/out/opt_2*.npz"))]
for day in days:
    out=f"cases/{day}.npz"
    if os.path.exists(out): continue
    if time.time()-T0>LIM: print("time",day); break
    t1=time.time(); z=np.load(R+f"itm5dec/out/opt_{day}.npz",allow_pickle=True); K=z["K"].astype(int); exp=str(z["expiry"]); bid=z["bid"]; ask=z["ask"]; ltp=z["ltp"]
    sp0=np.load(R+f"reprice7dec/out/spot_{day}.npz")["spot"].astype(float); sp,sa=ffill(np.where(sp0>0,sp0,np.nan))
    e=dt.datetime.fromisoformat(exp+" 15:30"); t0=dt.datetime.fromisoformat(day+" 09:15"); C={}; O=[]; I=[]; drop=0
    def col(k,c):
        if (k,c) not in C:
            j=np.flatnonzero(K==k)
            if not len(j): C[(k,c)]=None
            else:
                b,a,l=(x[:,j[0],c].astype(float) for x in (bid,ask,ltp)); ok=(b>0)&(a>=b)&(a-b<=np.maximum(.05*b,.5)); m,ag=ffill(np.where(ok,(a+b)/2,np.nan)); C[(k,c)]=(m,ag,ffill(np.where(ok,b,np.nan))[0],*ffill(np.where(l>0,l,np.nan)),ffill(np.where(ok,a-b,np.nan))[0])
        return C[(k,c)]
    for s in range(300,20101,300):
        if day=="2026-10-19" and s<6300: continue
        S=sp[s]
        if not (np.isfinite(S) and sa[s]<=5): drop+=1; continue
        mv=moves(sp,s); av=min(30,s//60); m=sp[s-60*np.arange(av+1)]; v30=float(np.mean(np.diff(m)**2)); I.append([s,S,v30,*mv,*reach(sp,s,sa)])
        T=(e-t0).total_seconds()-s; Ty=T/31536000.; k0=int(round(S/50)*50); a,b=col(k0,0),col(k0,1)
        F=k0+a[0][s]-b[0][s] if a is not None and b is not None and a[1][s]<=5 and b[1][s]<=5 else np.nan
        for c in (0,1):
            for o in OFF:
                k=int(round((S-o if c==0 else S+o)/50)*50); q=col(k,c)
                if q is None or q[1][s]>5 or not np.isfinite(q[0][s]): drop+=1; continue
                P=q[0][s]; g=[np.nan]*4
                if np.isfinite(F):
                    v=iv(F,k,Ty,P,c==0)
                    if np.isfinite(v): d1=(math.log(F/k)+v*v*Ty/2)/(v*math.sqrt(Ty)); g=[v,Phi(d1)-(c==1),phi(d1)/(F*v*math.sqrt(Ty)),-F*phi(d1)*v/(2*math.sqrt(Ty))/365/375]
                O.append([s,c,o,k,S,F,P,q[5][s],float(day==exp),*g,v30,*moves(q[0],s),*reach(q[0],s,q[1]),*reach(q[2],s,q[1]),*reach(q[3],s,q[4])])
    np.savez_compressed(out,opt=np.array(O,np.float32),idx=np.array(I,np.float32),drop=drop,expiry=exp); print(day,"options",len(O),"index",len(I),"dropped",drop,"%.1fs"%(time.time()-t1),flush=True)
