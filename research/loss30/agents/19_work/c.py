import sys,calendar,time,warnings; warnings.simplefilter('ignore')
sys.path.insert(0,'D:/ApexOptions/research/loss30')
import tools as L,numpy as np,pandas as pd
W='D:/ApexOptions/research/loss30/agents/19_work/'; N=22501; FEE=.30
class Z: pass
def ff(a):
    i=np.where(np.isfinite(a),np.arange(len(a)),-1); i=np.maximum.accumulate(i); r=a[np.maximum(i,0)].copy(); r[i<0]=np.nan; return r
def day(d,full=False):
    z=np.load(f'D:/ApexOptions/data/research/fastlab/{d}.npz'); D=Z(); D.day=d; D.K=z['K']; D.ix={int(k):i for i,k in enumerate(D.K)}; D.exp=str(z['expiry']); D.dte0=bool(z['dte0'])
    D.opt=z['opt']; D.fwd=ff(z['fwd']); D.fut=ff(z['fmid']); D.base=int(z['t_open'])
    s=L.B.day(d).spot; D.spot=ff(s[900:900+N].astype(float)); D.lag=z['lag']
    D.fs=pd.Series(D.fwd).ewm(alpha=.2,adjust=False).mean().values
    if full:
        D.fvol=z['fvol']; D.fbq=z['fbq']; D.faq=z['faq']; D.hw=z['hw']; D.w=z['w']; D.g=z['g']
    D.c={}
    return D
def q(D,k,rr,s=0):      # bid (0) or ask (1), carried
    key=(int(k),rr,s)
    if key not in D.c:
        i=D.ix.get(int(k)); D.c[key]=None if i is None else ff(D.opt[:,i,0 if rr=='CE' else 1,s].astype(float))
    return D.c[key]
def rows(period=None):
    F=L.facts(); F=F[~F.book.str.startswith(('conductor','trial'))]
    if period: F=F[F.period==period]
    b=F.day.map(lambda d:calendar.timegm(time.strptime(d,'%Y-%m-%d'))-19800+9*3600+900); F=F.assign(a=(F.t_in-b).astype(int),z=np.ceil(F.t_out-b).astype(int)); return F
first=lambda m:int(np.argmax(m)) if m.any() else 10**9
def sim(D,k,rr,i,x):    # entry at the ask of second i; returns net%, peak bid %, seconds, or None
    b,a=q(D,k,rr),q(D,k,rr,1)
    if b is None or i>=N-70 or not a[i]>0 or not b[i]>0: return None
    e=a[i]; sg=1 if rr=='CE' else -1; flat=20700 if D.dte0 else 22000; hor={'B20':1800,'B10':flat,'T12':flat,'LDR':900 if D.dte0 else 5400,'F12':flat,'FSW':180}[x]; end=min(i+hor,flat,N-3)
    if end<=i+5: return None
    m=1800
    while 1:
        j2=min(i+m,end); sl=slice(i+1,j2+1); B=b[sl]; M=.5*(B+a[sl]); r=100*(M/(.5*(e+b[i]) if 0 else e)-1)
        if x=='B20': h=(r>=20)|(r<=-10)
        elif x=='B10': h=(r>=10)|(r<=-10)
        elif x=='T12':
            s=D.spot[sl]*sg; bs=np.maximum.accumulate(np.r_[D.spot[i]*sg,s])[1:]; pk=np.maximum.accumulate(r); h=(bs-s>=12)|((pk>=18)&(1+r/100<=(1+pk/100)*.9))
        elif x=='F12':
            s=D.fut[sl]*sg-D.fut[i]*sg; bs=np.maximum(np.maximum.accumulate(s),0); h=bs-s>=12
        elif x=='FSW': s=(D.fut[sl]-D.fut[i])*sg; h=(s>=12)|(s<=-12)
        else:
            s=D.fs[sl]*sg; bs=np.maximum.accumulate(np.r_[D.fs[i]*sg,s])[1:]; g=np.maximum.accumulate(np.nan_to_num(B))/e-1; R=B/e-1; n=np.arange(1,len(B)+1)
            if D.dte0:
                f=np.where(g>=.6,.7*g,np.where(g>=.15,np.maximum(.02,.2*g),-9)); arm=g>=.7; h=(R<=-.15)|(arm&(B<=e*(1+g)*.92))|((bs-s>=25)&~arm)
            else:
                P=np.maximum.accumulate(np.nan_to_num(B)); lp=np.maximum.accumulate(np.where(np.r_[True,P[1:]>P[:-1]],n,0)); u=(g-.25)/.25
                f=np.where(g<.08,-9,np.where(n-lp>=120,np.maximum(.02,.55*g),np.where(g<.25,.02,np.where(g<.5,np.maximum(.02,g*(.45+.25*u)),.7*g)))); h=(R<=-.15)|(bs-s>=40)
            h=h|(R<=np.maximum.accumulate(f))
        j=first(h)
        if j<10**9 or j2>=end: break
        m*=4
    j=min(j,len(B)-1); o=i+1+j+1; return 100*(b[min(o,N-1)]/e-1)-FEE,100*(np.nanmax(B[:j+1])/e-1),j+1
