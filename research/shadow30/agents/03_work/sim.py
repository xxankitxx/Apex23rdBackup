"""One-second rebuild of the 12-minute breakout books on the taped prices. Decision at second i, bought at the ask at i+1, sold at the bid at j+1, 0.30 % charges."""
import sys,math; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import numpy as np,pandas as pd,bench30 as Q,bench as B
from scipy.ndimage import maximum_filter1d
S0=900            # 09:15:00
def sec(h,m): return (h*60+m-540)*60
N_=lambda x:0.5*(1+math.erf(x/math.sqrt(2)))
class Day:
    def __init__(s,day):
        D=B.day(day); s.day=day; s.D=D; sp=pd.Series(D.spot).where(D.spot>0).ffill().to_numpy(); s.sp=sp; s.n=B.N
        s.age=np.asarray(D.age[D.ix[B.SPOT]],float); p=pd.Series(np.where(np.arange(s.n)<S0,np.nan,sp))
        s.p=p; s.hl={}
        ks=[k.split('|') for k in D.keys if '|OPT|' in k]; exps=sorted({k[2] for k in ks}); s.exp=exps[0]; s.zero=s.exp==day
        dte=(np.datetime64(s.exp)-np.datetime64(day)).astype(int); s.lo=.65 if s.zero else .52 if dte>=3 else .60; s.dte=int(dte)
        s.opt={(k[4],float(k[3])):D.ix['|'.join(k)] for k in ks if k[2]==s.exp}; s.K=sorted({k for _,k in s.opt}); s.cc={}
        late=day>='2026-12-07'; s.end=sec(14,45) if s.zero else sec(15,30) if late else sec(15,15)
        s.flat=sec(15,0) if s.zero else sec(15,40) if late else sec(15,20)
        m=np.full(s.n,np.nan); 
        x=sp; 
        path=np.full(s.n,np.nan); net=path.copy(); i=np.arange(S0+3600,s.n); path[i]=sum(np.abs(x[i-60*k]-x[i-60*(k+1)]) for k in range(60)); net[i]=x[i]-x[i-3600]
        s.er=np.abs(net)/np.where(path>0,path,np.nan); s.erd=np.sign(net)
    def hilo(s,w):
        if w not in s.hl:
            a=s.p.shift(1); r=a.expanding(700) if w=='day' else a.rolling(w,min_periods=min(w,660))
            s.hl[w]=(r.max().to_numpy(),r.min().to_numpy())
        return s.hl[w]
    def pick(s,i,d):
        c=(i//60,d)
        if c in s.cc: return s.cc[c]
        L=s.D.ltp; best=None
        for k in s.K:
            a,b=s.opt.get(('CE',k)),s.opt.get(('PE',k))
            if a is None or b is None or not(L[a,i]>0 and L[b,i]>0): continue
            g=abs(L[a,i]-L[b,i])
            if best is None or g<best[0]: best=(g,k,L[a,i],L[b,i])
        out=None
        if best:
            _,k0,ca,pu=best; F=k0+ca-pu; sd=max(1,(max(ca,pu)-abs(ca-pu)/2)*2.5066); r='CE' if d>0 else 'PE'; c2=[]
            for k in s.K:
                j=s.opt.get((r,k))
                if j is None or not 20<=L[j,i]<=600: continue
                c2.append((N_((F-k)*d/sd),k,j))
            ok=[z for z in c2 if z[0]>=s.lo]; z=min(ok) if ok else max(c2) if c2 else None
            out=(z[1],z[2]) if z else None
        s.cc[c]=out; return out
def exit_(s,k,i,d,trail,lock,cap=None):
    """bought at i+1; returns second of the decision to sell, reason"""
    e=s.D.ask[k,i+1]; hi=min(s.flat,s.n-3); x=s.sp[i+1:hi]*d; bst=np.maximum.accumulate(x); a=np.flatnonzero(bst-x>=trail-1e-9); a=int(a[0]) if len(a) else len(x)
    why='TRAIL'
    if lock:
        L=s.D.ltp[k,i+1:i+1+a+1]; pk=np.maximum.accumulate(np.where(L>0,L,0)); q=np.flatnonzero((pk>=e*1.18)&(L<=pk*.9)&(L>0))
        if len(q) and q[0]<a: a=int(q[0]); why='LOCK'
    j=i+1+min(a,len(x)-1)
    return j,why,bst[j-i-1]*d
def run(s,ext=5.,w=720,trail=12.,trel=0,lock=True,quiet=0,er=0,hold=0,runaway=0,failed=0,failb=0,fade=0):
    """ext>0 retest book, 0 first touch. returns list of (i,d,strike,rr,entry,exit second,net%,why,type)"""
    H,Lw=s.hilo(w); sp=s.sp; out=[]; rt=None; sw=None; fb=None; i=S0+660; hs=None
    if quiet: h7,l7=s.hilo(720); up=np.flatnonzero(sp>h7); dn=np.flatnonzero(sp<l7)
    lv=None
    while i<s.end:
        d=0; ty=''
        if not np.isfinite(H[i]) or s.age[i]>5: rt=None; hs=None; i+=1; continue
        x=sp[i]
        if rt:
            rel=(x-rt[1])*rt[0]
            if rel<-3:
                if failed and rt[3]: fb=(rt[0],rt[1],i)
                rt=None
            elif i-rt[2]>300: rt=None
            elif not rt[3]:
                if rel>=ext: rt[3]=True
                i+=1; continue
            elif rel<=2: d=rt[0]; ty='RETEST'; lv=rt[1]; rt=None
            elif runaway and rel>=runaway: d=rt[0]; ty='RUNAWAY'; rt=None
            elif fade and rel>=fade: d=-rt[0]; ty='FADE'; rt=None
            else: i+=1; continue
        if (failed or failb) and not d and fb:
            if i-fb[2]>300: fb=None
            elif (fb[1]-x)*fb[0]>=(failed or failb): d=-fb[0]; ty='FAILED'; fb=None
        if not d:
            b=1 if x>H[i] else -1 if x<Lw[i] else 0
            if hold:
                if hs:
                    if (x-hs[1])*hs[0]<=0: hs=None
                    elif i-hs[2]>=hold: b=hs[0]; ty='HOLD'
                if not hs and b: hs=[b,H[i] if b>0 else Lw[i],i]
                if ty!='HOLD': i+=1; continue
            if b and sw and sw[0]==b and (x-sw[1])*b<=0: b=0
            if b and quiet:
                a=up if b>0 else dn; q=np.searchsorted(a,i); last=a[q-1] if q else S0
                if not ext and i-last<quiet: b=0
                elif ext and i-last<quiet: b=0
            if b and ext: rt=[b,H[i] if b>0 else Lw[i],i,False]; i+=1; continue
            if not b: i+=1; continue
            d=b; ty=ty or 'FIRST'; hs=None
        if er and not s.zero and not(s.er[i]>=er and s.erd[i]==d): i+=1; continue
        r=trade(s,i,d,trail if not trel else max(12.,trel*(H[i]-Lw[i])),lock,ty)
        if r is None: i+=1; continue
        out.append(r); sw=(d,r[9]); rt=None; fb=(d,lv,r[5]) if failb and ty=='RETEST' else None; hs=None; i=r[5]+2
    return out
def trade(s,i,d,trail,lock,ty):
    c=s.pick(i,d)
    if c is None: return None
    K,k=c; D=s.D; e=D.ask[k,i+1]
    if not e>0 or i+3>=s.flat: return None
    j,why,b=exit_(s,k,i,d,trail,lock); q=j+1
    while q<s.n-1 and not D.bid[k,q]>0: q+=1
    return (i,d,K,'CE' if d>0 else 'PE',float(e),q,(D.bid[k,q]/e-1)*100-B.FEES,why,ty,b,(D.ltp[k,q]/D.ltp[k,i+1]-1)*100 if D.ltp[k,i+1]>0 else np.nan)
COL='i d strike rr entry j cost why ty best gross'.split()
def frame(day,o):
    x=pd.DataFrame(o,columns=COL); x['day']=day; x['t_in']=x.i; return x
