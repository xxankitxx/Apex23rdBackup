"""Agent 09: one small rebuild of four rules (sq_expand, rev_fbreak, noise_brk, itm_vw) that runs on the one-second tape AND on two-year minute bars.
Index = Nifty spot (the books use the call-put forward: same shape, 20-40 points away). Cost: tape = ask to bid + 0.30 %; bench 0.51 %."""
import sys,os; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q,bench as B,numpy as np,pandas as pd,functools
C09="C:/Users/Ankit Madhogaria/AppData/Local/Temp/claude/s/656832260553/scratchpad/c09"
USEF=True   # tape readings use the call-put forward, as the books do
def roll(a,w,mx): s=pd.Series(a).rolling(w,min_periods=1); return (s.max() if mx else s.min()).values
class Tape:
    st=1
    def __init__(s,d):
        s.day=d; s.D=D=B.day(d); s.N=22500; sp=pd.Series(D.spot[900:900+s.N]).ffill().bfill().values; FF=None; s.f=pd.Series(sp).ewm(alpha=.2,adjust=False).mean().values; s.sp=sp; s.h=s.l=s.f
        ex=sorted({k.split('|')[2] for k in D.keys if '|OPT|' in k}); s.ex=min(e for e in ex if e>=d); s.dte0=s.ex==d
        s.o={(int(k.split('|')[3]),k.split('|')[4][0].lower()):i for i,k in enumerate(D.keys) if '|OPT|'+s.ex+'|' in k}
        if USEF:
            ks=sorted({k for k,r in s.o if (k,'c') in s.o and (k,'p') in s.o}); P=[]
            for k in ks:
                jc,jp=s.o[(k,'c')],s.o[(k,'p')]; x=k+D.ltp[jc,900:900+s.N].astype(float)-D.ltp[jp,900:900+s.N]; x[(D.age[jc,900:900+s.N]>5)|(D.age[jp,900:900+s.N]>5)]=np.nan; P.append(x)
            if P:
                P=np.array(P); w=np.abs(np.array(ks)[:,None]-sp[None]); w[~np.isfinite(P)]=np.inf; o=np.argsort(w,0)[:2]; v=np.take_along_axis(P,o,0); wv=np.take_along_axis(w,o,0); v[wv>150]=np.nan
                with np.errstate(all='ignore'):
                    import warnings; warnings.simplefilter('ignore'); F=np.nanmean(v,0)
                F[np.abs(F-sp)>150]=np.nan; b=pd.Series(F-sp).ffill().bfill().fillna(0).values; F=sp+b; s.fw=F
                s.f=pd.Series(F).ewm(alpha=.2,adjust=False).mean().values; s.h=s.l=s.f
        s.mc=s.f[59::60]; s.mh=s.f.reshape(375,60).max(1); s.ml=s.f.reshape(375,60).min(1)
    def fwd(s,i):
        f=s.sp[i]; c=[k for k,r in s.o if (k,'c') in s.o and (k,'p') in s.o]
        for k in sorted(set(c),key=lambda k:abs(k-f))[:3]:
            a=s.D.ltp[s.o[(k,'c')],i+900]-s.D.ltp[s.o[(k,'p')],i+900]
            if a==a and s.D.age[s.o[(k,'c')],i+900]<15 and s.D.age[s.o[(k,'p')],i+900]<15: return k+a
        return f+20
    def pick(s,i,sg,m,far=80):
        F=s.fwd(i); r='c' if sg>0 else 'p'; best=None
        for (k,q),j in s.o.items():
            if q!=r or not s.D.ask[j,i+900]>0 or not s.D.bid[j,i+900]>0 or s.D.age[j,i+900]>5: continue
            x=abs(sg*(F-k)-m)
            if x<=far and (best is None or x<best[0]): best=(x,k)
        return None if best is None else (best[1],r)
    def trade(s,i,sg,key,X,lvl=None):
        """signal at row i: ask at i+1, then exits second by second, bid one second after the signal"""
        D=s.D; j=s.o[key]; a=900+i+1; e=D.ask[j,a]
        if not e>0: return None
        bid=D.bid[j]; f=s.f; best=f[i]; pk=e; tp=i+1; end=min(i+1+X['hold'],22500-601); q=i+2
        while q<end:
            b=bid[q+900]; f1=f[q]; best=max(best,f1) if sg>0 else min(best,f1)
            if b>0:
                if b>pk: pk=b; tp=q
                fl=X['floor'](pk/e-1,q-tp)
                if b<=e*(1-X['sl']) or (fl is not None and b<=e*(1+fl)) or b>=e*(1+X.get('tp',9)): break
            if (best-f1)*sg>=X['trail'] or (lvl is not None and (f1-lvl)*sg<0): break
            q+=1
        z=q+901
        while z<B.N-1 and not bid[z]>0: z+=1
        return (bid[z]/e-1)*100-B.FEES,q+1,(pk/e-1)*100
class Mins:
    st=60
    def __init__(s,d):
        z=np.load(f"{C09}/{d}.npz"); s.day=d; s.ex=str(z['exp']); s.dte0=s.ex==d; s.N=375; sp=pd.DataFrame(z['sp']).ffill().bfill().values.astype(float); s.ok=np.isfinite(z['sp'][:,3]).sum()>300
        s.so,s.h,s.l,s.f=sp.T; s.mc,s.mh,s.ml=s.f,s.h,s.l; O=z['o'].astype(float); s.O=O; s.o={(int(k[:-1]),k[-1]):i for i,k in enumerate(z['k'])}
        s.c=pd.DataFrame(O[:,:,3].T).ffill().values.T; s.fut=z['fut']
    @classmethod
    def fromtape(cls,T):
        s=cls.__new__(cls); s.day,s.ex,s.dte0,s.N=T.day,T.ex,T.dte0,375; r=T.sp.reshape(375,60); s.so,s.h,s.l,s.f=r[:,0],r.max(1),r.min(1),r[:,-1]; s.mc,s.mh,s.ml=s.f,s.h,s.l; s.ok=True
        s.o=dict(T.o); k=list(s.o); L=np.array([pd.Series(T.D.ltp[T.o[x]][900:900+22500]).ffill().values for x in k]).reshape(len(k),375,60); s.o={x:i for i,x in enumerate(k)}
        with np.errstate(all='ignore'): s.O=np.stack([L[:,:,0],np.nanmax(L,2),np.nanmin(L,2),L[:,:,-1],np.ones(L.shape[:2])],2)
        s.c=s.O[:,:,3]; return s
    def fwd(s,m):
        f=s.f[m]
        for k in sorted({k for k,_ in s.o},key=lambda k:abs(k-f))[:3]:
            if (k,'c') in s.o and (k,'p') in s.o:
                a=s.c[s.o[(k,'c')],m]-s.c[s.o[(k,'p')],m]
                if a==a: return k+a
        return f+20
    def pick(s,m,sg,mm,far=80):
        F=s.fwd(m); r='c' if sg>0 else 'p'; best=None
        if m+1>=375: return None
        for (k,q),j in s.o.items():
            if q!=r or not s.O[j,m+1,0]>3: continue
            x=abs(sg*(F-k)-mm)
            if x<=far and (best is None or x<best[0]): best=(x,k)
        return None if best is None else (best[1],r)
    def trade(s,m,sg,key,X,lvl=None):
        o=s.O[s.o[key]]; e=o[m+1,0]
        if not e>0: return None
        pk=e; tp=m+1; best=s.f[m]; q=m+1; end=min(m+1+X['hold']//60,365); p=None
        while q<end:
            op,h,l,c=o[q,:4]
            if op==op:
                fl=X['floor'](pk/e-1,(q-tp)*60); st=e*(1-X['sl']); st=max(st,e*(1+fl)) if fl is not None else st
                if l<=st: p=min(st,op) if q>m+1 else st; break
                if h>=e*(1+X.get('tp',9)): p=e*(1+X['tp']); break
            w=s.l[q] if sg>0 else s.h[q]
            if (best-w)*sg>=X['trail']: p=s.c[s.o[key],q]; break
            if lvl is not None and (s.f[q]-lvl)*sg<0: p=o[q+1,0] if o[q+1,0]>0 else s.c[s.o[key],q]; break
            if op==op and h>pk: pk=h; tp=q
            z=s.h[q] if sg>0 else s.l[q]; best=max(best,z) if sg>0 else min(best,z); q+=1
        if p is None: p=s.c[s.o[key],min(q,374)-1]
        return (p/e-1)*100-.51,min(q,374),(pk/e-1)*100
def sqx(z):
    return dict(sl=.15,trail=25 if z else 40,hold=900 if z else 5400,floor=lambda g,t:.5*g if g>=.30 else 0. if g>=.15 else None)
RVX=dict(sl=.13,tp=.20,trail=1e9,hold=2400,floor=lambda g,t:None)
def _lad(g,t):
    if g<.08: return None
    if t>=120: return max(.02,.55*g)
    return .02 if g<.25 else g*(.45+.25*(g-.25)/.25) if g<.5 else .7*g
LADN=dict(sl=.15,trail=40,hold=5400,floor=_lad)
LADX=dict(sl=.15,trail=25,hold=900,floor=lambda g,t:.7*g if g>=.60 else max(.02,.2*g) if g>=.15 else None)
M=dict(sq=(41,48),rv=(46,46),nb=(46,46),iv=(47,47),ch=(44,44))   # points in the money by the forward (normal, expiry): medians of the live strikes, calib.py
def sq_sig(S,C=.6,W=900,M0=.0015):
    st=S.st; w,g=W//st,60//st; n=S.N; bh=np.r_[np.full(g+1,np.nan),roll(S.h,w,1)][:n]; bl=np.r_[np.full(g+1,np.nan),roll(S.l,w,0)][:n]   # rows i-g-w .. i-g-1
    rh=np.r_[np.nan,roll(S.f,g,1)][:n]; rl=np.r_[np.nan,roll(S.f,g,0)][:n]; b=900//st; R=[S.h[k:k+b].max()-S.l[k:k+b].min() for k in range(0,n,b)]; op=S.f[0]; last={1:-10**9,-1:-10**9}; out=[]; f=S.f
    typ=np.array([np.median(R[:i//b]) if i//b>=3 else np.nan for i in range(0,n)]) if st==60 else np.repeat([np.median(R[:k]) if k>=3 else np.nan for k in range(len(R))],b)
    tight=bh-bl<=C*typ; up=tight&(f-op>=M0*op)&(f>bh+1)&(rh<=bh+1); dn=tight&(f-op<=-M0*op)&(f<bl-1)&(rl>=bl-1)
    for i in np.flatnonzero(up|dn):
        sg=1 if up[i] else -1
        if (i-last[sg])*st<900: continue
        last[sg]=i
        if 2700<=i*st<=(18000 if S.dte0 else 18900): out.append((int(i),sg,(bl[i],bh[i])))
    return out
def rv_sig(S,mature=1200,lv=()):
    if S.st==1: path=[(i,x) for i,x in enumerate(S.f)]
    else: path=[(m*60+15*k,x) for m in range(S.N) for k,x in enumerate((S.so[m],S.l[m],S.h[m],S.f[m]) if S.f[m]>=S.so[m] else (S.so[m],S.h[m],S.l[m],S.f[m]))]
    hi=lo=path[0][1]; hi_i=lo_i=0; ep={}; out=[]; src=[('d',1),('d',-1)]+[('y',1),('y',-1)]*bool(lv)
    for r,f in path:
        for key in src:
            sg=key[1]; e=ep.get(key)
            if e is None:
                if key[0]=='d': L,Li=(hi,hi_i) if sg>0 else (lo,lo_i)
                else: L,Li=(lv[0] if sg>0 else lv[1]),-10**6
                if sg*(f-L)>0 and r-Li>=mature and not(key[0]=='y' and ep.get((key,'out'),False)): ep[key]=[L,r,f]
                if key[0]=='y': ep[(key,'out')]=sg*(f-L)>0
                continue
            if sg*(f-e[2])>0: e[2]=f
            if r-e[1]>900 or sg*(e[2]-e[0])>30: ep[key]=None
            elif sg*(f-e[0])<=-3:
                if sg*(e[2]-e[0])>=3: out.append((r//S.st,-sg,None))
                ep[key]=None
        if f>hi: hi,hi_i=f,r
        if f<lo: lo,lo_i=f,r
    return [x for x in out if 2700<=x[0]*S.st<=18900]
def seq(S,sig,X,mm,cool=60,cap=99,lvl=None):
    """one position at a time. Returns rows (day,i,sg,strike,net,out,peak)"""
    T=[]; free=-10**9
    for i,sg,x in sig:
        if i*S.st<free or len(T)>=cap: continue
        k=S.pick(i,sg,mm)
        if k is None: T.append((S.day,i*S.st,sg,None,None,None,None)); continue
        r=S.trade(i,sg,k,X,None if lvl is None else lvl(sg,x))
        if r is None: continue
        T.append((S.day,i*S.st,sg,k[0],r[0],r[1]*S.st,r[2])); free=r[1]*S.st+cool
    return T
COL=['day','t_in','sg','strike','cost','t_out','peak_bid']
def frame(rows):
    d=pd.DataFrame(rows,columns=COL); m=int(d.cost.isna().sum()); d=d[d.cost.notna()].copy(); d['cost']=d.cost.astype(float); d['peak_bid']=d.peak_bid.astype(float); d.attrs['nostrike']=m; return d
def spots():
    """minute closes, highs, lows of every session: database to 13 Nov 2026, tape after"""
    z=np.load(C09+'/spot_all.npz'); o={}
    for d,s in zip(z['d'],z['s']):
        if np.isfinite(s[:,3]).sum()>300: q=pd.DataFrame(s).ffill().bfill().values.astype(float); o[str(d)]=(q[:,3],q[:,1].max(),q[:,2].min())
    p=C09+'/tape_spot.npz'
    if not os.path.exists(p):
        ds=[d for d in B.days()]; v=[]
        for d in ds: sp=pd.Series(B.day(d).spot[900:900+22500]).ffill().bfill().values; v.append(sp[59::60])
        np.savez(p,d=ds,v=v)
    z=np.load(p)
    for d,v in zip(z['d'],z['v']):
        if str(d) not in o: o[str(d)]=(v,v.max(),v.min())
    return o
def bands(sp):
    ds=sorted(sp); out={}
    for n,d in enumerate(ds):
        if n<14: continue
        out[d]=(np.mean([abs(sp[x][0]/sp[x][0][0]-1) for x in ds[n-14:n]],0),sp[ds[n-1]][0][-1],sp[ds[n-1]][1:])
    return out
def nb_run(S,band,again=None,X=LADN):
    if S.dte0 or band is None: return []
    w,pc,_=band; op=S.f[0]; up,dn=max(op,pc)*(1+w),min(op,pc)*(1-w); st=0; T=[]; free=-10**9; c=S.mc; sold=None; per=60//S.st
    for b in range(5,345):
        s=1 if c[b]>up[b] else -1 if c[b]<dn[b] else 0; i=(b+1)*per-1; go=s!=0 and s!=st; kind='first'
        if not go and again is not None and s!=0 and sold and sold[1]==s and i*S.st-sold[0]>=again*60 and s*c[b]>max(s*c[:b]): go,kind=True,'again'
        st=s
        if not go or i*S.st<free: continue
        k=S.pick(i,s,M['nb'][0]); r=k and S.trade(i,s,k,X)
        if not r: T.append((S.day,i*S.st,s,None,None,None,None)); continue
        T.append((S.day,i*S.st,s,k[0],r[0],r[1]*S.st,r[2])); free=r[1]*S.st+60; sold=(r[1]*S.st,s)
    return T

def ch_sig(S,rent=1.0):
    """new 10-minute high or low while the last 15 minutes' movement, measured against the option's own implied movement, is at least `rent`"""
    st=S.st; n=S.N; w=600//st; f=S.f; hi=np.r_[np.nan,roll(S.h,w,1)][:n]; lo=np.r_[np.nan,roll(S.l,w,0)][:n]; k=60//st; d=np.full(n,np.nan); d[k:]=(f[k:]-f[:-k])**2; rv=pd.Series(d).rolling(900//st,min_periods=900//st).mean().values
    last={1:-10**9,-1:-10**9}; prev={1:False,-1:False}; out=[]; dd=(pd.Timestamp(S.ex)-pd.Timestamp(S.day)).days
    c=np.flatnonzero((f>hi)|(f<lo)); iv={}; lastrow={1:-9,-1:-9}
    for i in c:
        sg=1 if f[i]>hi[i] else -1
        if not rv[i]==rv[i]: continue
        m=i*st//60
        if m not in iv: iv[m]=S.iv(i,dd)
        v=iv[m]; R=rv[i]*365*375/(f[i]**2*v*v) if v else 0; on=R>=rent; was=prev[sg] and lastrow[sg]==i-1; lastrow[sg]=i; prev[sg]=on
        if on and not was and (i-last[sg])*st>=600: last[sg]=i; out.append((int(i),sg,round(float(R),2)))
    return [x for x in out if x[0]*st<=20700]
def _iv(S,i,dd):
    F=S.fwd(i); T=(dd+(22500-i*S.st)/86400)/365
    for k in sorted({k for k,_ in S.o},key=lambda k:abs(k-F))[:2]:
        if (k,'c') in S.o and (k,'p') in S.o:
            a,b=S.o[(k,'c')],S.o[(k,'p')]; x=(S.D.ltp[a,i+900]+S.D.ltp[b,i+900]) if S.st==1 else S.c[a,i]+S.c[b,i]
            if x>abs(F-k): return (x-.35*abs(F-k)*0)/(F*.7979*T**.5)
    return None
Tape.iv=Mins.iv=_iv
def jband():
    """the nightly band file the live book itself reads (forward based)"""
    import json; J=json.load(open('D:/ApexOptions/data/learning/noise_band.json')); return {d:(np.asarray(b['prof'],float),float(b['pc']),None) for d,b in J['days'].items()}
