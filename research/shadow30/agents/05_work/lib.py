from simx import *
from math import log,sqrt,erf,exp,pi
g=pd.read_csv('xs.csv',low_memory=False); PD_=json.load(open('D:/ApexOptions/data/learning/day_levels.json'))
ncdf=lambda x:.5*(1+erf(x/sqrt(2))); npdf=lambda x:exp(-x*x/2)/sqrt(2*pi)
BAND=lambda dte:(.52,.70) if dte>=3 else (.60,.80) if dte>=1 else (.65,.85)
def price(F,K,T,s,c):
    a=s*sqrt(T); d1=(log(F/K)+a*a/2)/a; return F*ncdf(d1)-K*ncdf(d1-a) if c else K*ncdf(a-d1)-F*ncdf(-d1)
def iv(p,F,K,T,c):
    lo,hi=.01,2.
    if p<=price(F,K,T,lo,c): return None
    for _ in range(35):
        m=(lo+hi)/2
        if price(F,K,T,m,c)<p: lo=m
        else: hi=m
    return m
class Day2:
    def __init__(s,day):
        s.D=D=B.day(day); s.day=day; s.C={}
        for k,i in D.ix.items():
            if '|OPT|' in k: _,_,e,K,rr=k.split('|'); s.C[(e,int(K),rr)]=i
        s.exp=min(e for e,_,_ in s.C if e>=day); s.dte=(pd.Timestamp(s.exp)-pd.Timestamp(day)).days
        s.T0=(pd.Timestamp(s.exp+' 15:30')-pd.Timestamp(day+' 09:00')).total_seconds()
    def mid(s,k,i): b,a=s.D.bid[k,i],s.D.ask[k,i]; return (a+b)/2 if a>0 and b>0 else None
    def T(s,i): return max(s.T0-i,600 if s.dte==0 else 60)/(365*86400)
    def fwd(s,i):
        sp=s.D.spot[i]; q=[]
        for (e,K,r),k in s.C.items():
            if e==s.exp and r=='CE' and (e,K,'PE') in s.C:
                a,b=s.mid(k,i),s.mid(s.C[(e,K,'PE')],i)
                if a and b: q.append((abs(K-sp),K+a-b))
        q=[f for _,f in sorted(q)[:2]]; F=float(np.mean(q)) if q else sp
        return F if abs(F-sp)<150 else sp
    def gr(s,k,K,rr,i,F=None):
        F=F or s.fwd(i); T=s.T(i); m=s.mid(k,i)
        if not m: return None
        v=iv(m,F,K,T,rr=='CE') or .05; a=v*sqrt(T); d1=(log(F/K)+a*a/2)/a; pdf=npdf(d1)
        return dict(delta=ncdf(d1) if rr=='CE' else ncdf(d1)-1,gamma=pdf/(F*a),theta=-(F*pdf*v)/(2*sqrt(T))/365/375,iv=v,K=K,k=k,ask=s.D.ask[k,i],ltp=s.D.ltp[k,i])
    def side(s,rr,i):
        F=s.fwd(i); o=[s.gr(k,K,r,i,F) for (e,K,r),k in s.C.items() if e==s.exp and r==rr]; return [x for x in o if x and 20<=x['ltp']<=600]
    def band(s,rr,i):
        lo,hi=BAND(s.dte); o=s.side(rr,i); z=[x for x in o if lo<=abs(x['delta'])<=hi] or [x for x in o if abs(x['delta'])>=lo]
        return min(z,key=lambda x:abs(x['delta'])) if z else None
    def room(s,x,i,K=1.):   # True = refuse
        need=.10*x['ask']-x['theta']*15; a,b=.5*x['gamma'],abs(x['delta']); q=(-b+sqrt(b*b+4*a*need))/(2*a) if a>0 else need/b
        w=s.D.spot[max(0,i-900):i+1]; return q>K*max(1.,np.nanmax(w)-np.nanmin(w))
    def high(s,k,i,p=2.):
        b,a=s.D.bid[k,i-300:i+1],s.D.ask[k,i-300:i+1]; m=np.where((a>0)&(b>0),(a+b)/2,np.nan)
        return bool(m[-1]>=np.nanmax(m)*(1-p/100))
    def legs(s,i,d):       # start and end second of the 45-minute impulse
        lo=max(900,i-2700); w=s.D.spot[lo:i+1]; a,b=lo+int(np.nanargmin(w)),lo+int(np.nanargmax(w)); return (a,b) if d>0 else (b,a)
ORW=2700
def prior(day):
    ds=[x for x in B.days() if x<day]; ks=sorted(k for k in PD_ if k<day) if isinstance(PD_,dict) else []
    return PD_[ks[-1]] if ks else {}
def levels(M,i,d,gap=5.):
    S=M.D.spot; sp=S[i]; w=S[900:i+1]; o=S[900:min(i,900+ORW)+1]; p=prior(M.day); L=[p.get('hi'),p.get('lo'),p.get('close'),np.nanmax(w),np.nanmin(w),np.nanmax(o),np.nanmin(o)]
    c=round(sp/100)*100; L=[x for x in L if x]+[c+q*100 for q in(-2,-1,0,1,2)]
    return sorted([(float(x),'') for x in L if (x-sp)*d>=gap],key=lambda x:(x[0]-sp)*d)
