import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, numpy as np, pandas as pd, datetime as dt
from math import log,sqrt,erf,exp
N=lambda x:.5*(1+erf(x/sqrt(2)))
S=lambda h,m,s=0:(h-9)*3600+m*60+s
hms=lambda s:'%02d:%02d:%02d'%(9+s//3600,s%3600//60,s%60)
DAYS=B.days(); _pr={}
def prior(day):
    if not _pr:
        for a,b in zip(DAYS,DAYS[1:]):
            sp=B.day(a).spot; e=S(15,30) if a>='2026-12-07' else S(15,15); w=sp[S(9,15):e]; _pr[b]=(np.nanmax(w),np.nanmin(w),w[~np.isnan(w)][-1])
    return _pr.get(day)
BANDS={'z':(.65,.85),'1':(.60,.80),'3':(.52,.70)}
def exp0(D):
    return min(k.split('|')[2] for k in D.keys if 'OPT' in k and k.split('|')[2]>=D.day)
def fwd(D,i,e):
    v=[];s=D.spot[i]
    for k in D.keys:
        p=k.split('|')
        if len(p)>3 and p[2]==e and p[4]=='CE' and abs(float(p[3])-s)<=250:
            q=k[:-2]+'PE'
            if q in D.ix:
                a,b=D.ix[k],D.ix[q]
                if D.age[a,i]<15 and D.age[b,i]<15: v.append(float(p[3])+(D.bid[a,i]+D.ask[a,i]-D.bid[b,i]-D.ask[b,i])/2)
    v=[x for x in v if x==x]
    return np.median(v) if v else np.nan
def delta(F,K,T,px,cp):
    lo,hi=.01,2.
    for _ in range(40):
        v=(lo+hi)/2; sd=v*sqrt(T); d1=(log(F/K)+sd*sd/2)/sd; c=F*N(d1)-K*N(d1-sd)
        if cp=='PE': c-=F-K
        if c>px: hi=v
        else: lo=v
    return (N(d1) if cp=='CE' else N(-d1)),v
def pick(D,i,cp,full=False):
    """nearest-the-money contract inside the engine's delta band; None if not on the px tape"""
    e=exp0(D); dte=(dt.date.fromisoformat(e)-dt.date.fromisoformat(D.day)).days; lo,hi=BANDS['z' if dte==0 else '3' if dte>=3 else '1']
    F=fwd(D,i,e); 
    if F!=F: F=D.spot[i]
    T=(dte*86400+S(15,30)-i)/86400/365; c=[]
    for k in D.keys:
        p=k.split('|')
        if len(p)>3 and p[2]==e and p[4]==cp and D.age[D.ix[k],i]<15:
            px=D.ltp[D.ix[k],i]
            if 20<=px<=600: c.append((delta(F,float(p[3]),T,px,cp)[0],k))
    a=[x for x in c if lo<=x[0]<=hi] or [x for x in c if x[0]>=lo]
    if full: return F,sorted(c)
    return min(a)[1] if a else None
def levels(D,i,d,hi,lo):
    s=float(D.spot[i]); o=[]; w=D.spot[S(9,15):i+1]; p=prior(D.day)
    if p: o+=[*map(float,p)]
    o+=[np.nanmax(w),np.nanmin(w),hi,lo]+[round(s/100)*100+k*100 for k in (-2,-1,0,1,2)]
    o=[x for x in o if (x-s)*d>=15]; return min(o,key=lambda x:(x-s)*d) if o else None
def orb_walk(D,key,b,d,hi,lo,stop=10.,entry=None,lag=1,tgt='x'):
    """b = second filled. sells at the bid `lag` s after the trigger. returns net %, sold second, reason, lowest last price"""
    k=D.ix[key]; L=D.ltp[k]; e=L[b] if entry is None else entry; t=levels(D,b,d,hi,lo) if tgt=='x' else tgt; opp=lo if d>0 else hi; best=e; arm=False; end=S(15,0); r='TIME'; mn=1e9
    for j in range(b+1,end):
        p,s=L[j],D.spot[j]; mn=min(mn,p); best=max(best,p); arm=arm or p>=e*1.18
        if (s-opp)*d<=0: r='OPP';break
        if t is not None and (s-t)*d>=0: r='BOOK';break
        if p<=e*(1-stop/100): r='STOP';break
        if arm and p<=round(best*.9,2): r='LOCK';break
    else: j=end
    x=j+lag
    return (D.bid[k,x]/D.ask[k,b]-1)*100-B.FEES,x,r,mn
def edge_walk(D,key,b,tg=20,st=10,hold=1800,entry=None,lag=1):
    k=D.ix[key]; L=D.ltp[k]; e=L[b] if entry is None else entry; end=min(b+hold,S(15,0)); w=L[b+1:end]; h=np.nonzero((w>=e*(1+tg/100))|(w<=e*(1-st/100)))[0]
    j=b+1+h[0] if len(h) else end; x=j+lag
    return (D.bid[k,x]/D.ask[k,b]-1)*100-B.FEES,x,('T' if L[j]>e else 'S') if len(h) else 'TIME'
