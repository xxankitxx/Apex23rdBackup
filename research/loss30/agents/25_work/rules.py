"""signals: s,h,l = price arrays; u = steps in a minute; op,end = first and last step; every signal (step, side)"""
import numpy as np, pandas as pd
def run(s,h,l,u,op,end,px,tvf,expiry,hrs,settings=None,every=1):
    """px(sg,i)->(key,price) nearest contract; tvf(i)->time value of nearest call+put; hrs(i)=trading hours left to expiry"""
    S={}; add=lambda n,x,i,g:S.setdefault((n,x),[]).append((i,g)); n=len(s)
    for g in (1,-1):                                         # R1
        p=g*s
        for X in (.33,.5,.67):
            e=-1e9; ei=lo=None; done=False
            for i in range(op,end):
                if p[i]>=e: e=p[i]; ei=i; lo=p[i]; done=False; continue
                lo=min(lo,p[i]); dip=(e-lo)/s[i]*100
                if not done and 10*u<=i-ei<=60*u and .12<=dip<=.35 and p[i]>=lo+X*(e-lo) and p[i]<e: add('R1',X,i,g); done=True
        for X in (.08,.12,.16):                               # R4
            last=-10**9
            for i in range(op+60*u,end,max(1,u//4)):
                if i-last<60*u: continue
                a=p[i-60*u]; mv=p[i]-a
                if mv/s[i]*100<.15: continue
                w=p[i-60*u:i+1]; dd=(np.maximum.accumulate(w)-w).max()/s[i]*100
                if dd<=X and (w[5*u:]-w[:-5*u]).max()<=mv/2: add('R4',X,i,g); last=i
    if expiry:                                               # R2
        K0=np.round(s/50)*50
        for X in (25,30,35):
            K=None; c=0; armed=None
            for i in range(op,end):
                if K0[i]==K and abs(s[i]-K)<=20: c+=1
                elif abs(s[i]-K0[i])<=20 and (K is None or K0[i]!=K): K=K0[i]; c=1
                elif K is not None and abs(s[i]-K)>20: c=0
                if c>=20*u: armed=K; t=i
                if armed is not None:
                    if abs(s[i]-armed)>=X: add('R2',X,i,1 if s[i]>armed else -1); armed=None; K=None; c=0
                    elif i-t>10*u: armed=None
    for g in (1,-1):                                         # R3
        for X in (8,12,16):
            f=X*(2 if expiry else 1); need=1.5 if expiry else 1.25; hist={}; done=False
            for i in range(op,end,max(1,u//12)):
                q=px(g,i)
                if q is None: continue
                k,v,ser=q; a=max(op,i-30*u); w=ser[a:i+1]
                if not np.isfinite(w).any(): continue
                j=int(np.nanargmax(w)); b=w[j]; m=np.nanmin(w[:j+1]); up=b/m>=need
                if not up: done=False; continue
                if v<=b*(1-f/100):
                    if not done: add('R3',X,i,-g); done=True
                elif v>=b*.999: done=False
    q=np.full(n,np.nan); hh=pd.Series(h); ll=pd.Series(l)    # R5, R6
    hh.iloc[:op]=np.nan; ll.iloc[:op]=np.nan; r60=(hh.rolling(60*u,min_periods=20*u).max()-ll.rolling(60*u,min_periods=20*u).min()).values
    st=max(1,u//4)
    for i in range(op+30*u,end,st):
        t=tvf(i)
        if t is not None and t>0: q[i]=r60[i]/(2.09*t/np.sqrt(max(hrs(i),.25)))
    for X in (.9,1.2,1.5):
        prev=None; last=-10**9
        for i in range(op+30*u,end,st):
            if not np.isfinite(q[i]): continue
            if prev is not None and prev<X<=q[i] and i-last>=30*u: g=1 if s[i]>=s[i-30*u] else -1; add('R5',X,i,g); add('R6',X,i,g); last=i
            prev=q[i]
    return S
