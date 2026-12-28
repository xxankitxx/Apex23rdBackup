"""Rule functions. b = bid % over buy each second from entry, sp = Nifty points in the trade's favour, bs = buyers' share of size, gp = future lead. Return first second or None."""
import numpy as np
ARM=5.
def ma(x,n):
    x=np.asarray(x,float); ok=np.isfinite(x); c=np.cumsum(np.where(ok,x,0)); k=np.cumsum(ok); c=np.r_[0,c]; k=np.r_[0,k]; i=np.arange(1,len(x)+1); j=np.maximum(0,i-n)
    return (c[i]-c[j])/np.maximum(1,k[i]-k[j])
def first(m): 
    q=np.flatnonzero(m); return int(q[0]) if len(q) else None
def prep(b,sp):
    rb=np.fmax.accumulate(b); new=np.r_[True,rb[1:]>rb[:-1]]; pk=np.maximum.accumulate(np.where(new,np.arange(len(b)),0)); return rb,pk
def r1(b,sp,bs,gp,X):
    rb,_=prep(b,sp); best=-1e9; st=0; low=0; bt=0
    for t in range(len(b)):
        x=sp[t]
        if x!=x: continue
        if x>best: best=x; st=0; low=x
        elif st==0:
            low=min(low,x)
            if best-low>=X and x-low>=.5*(best-low): st=1
        elif x<low:
            if rb[t]>=ARM: return t
            st=0; low=x                               # not armed yet: start again from here
    return None
def r2(b,sp,bs,gp,S):
    rb,pk=prep(b,sp); t=np.arange(len(b)); z=np.maximum(0,pk-60)
    import pandas as pd; mn=pd.Series(b).rolling(61,min_periods=1).min().to_numpy()[pk]
    return first((rb>=ARM)&(rb-mn>=7)&(t-pk>=S))
def r3(b,sp,bs,gp,V):
    rb,pk=prep(b,sp); m=ma(b,10); s=ma(sp,10)
    for t in np.flatnonzero(rb>=ARM):
        p=pk[t]
        if t-p<10 or t%2: continue
        c=np.flatnonzero(s[:p+1]<=s[t])
        if len(c) and m[c[-1]]-m[t]>=V: return int(t)
    return None
def r4(b,sp,bs,gp,Q):
    if bs is None: return None
    rb,_=prep(b,sp); return first((rb>=ARM)&(rb-b>=2)&(ma(bs,30)<Q)&(np.arange(len(b))>=30))
def r5(b,sp,bs,gp,G):
    if gp is None: return None
    rb,pk=prep(b,sp); g=ma(gp,10); return first((rb>=ARM)&(g[pk]-g>=G))
RULES={'R1 lower high+low':(r1,(6,10,15)),'R2 flash':(r2,(20,45,90)),'R3 premium fails':(r3,(3,5,7)),'R4 sellers size':(r4,(.40,.33,.25)),'R5 future first':(r5,(3,5,8))}
