from lib import *
def ema(sp,tau=5.):
    f=np.full(len(sp),np.nan); a=1/tau; p=np.nan
    for i,x in enumerate(sp):
        if np.isfinite(x) and x>0: p=x if not np.isfinite(p) else p+a*(x-p)
        f[i]=p
    return f
_F={}
def fsm(D):
    if D.day not in _F:
        s=D.spot.copy(); s[:900]=np.nan; _F.clear(); _F[D.day]=ema(s)
    return _F[D.day]
def exitc(D,k,s,ce,exp,sl=.15,clock=900,last=None,px=None):
    """today's c20_9y exits; clock>900 = keep past 15 min only while bid>entry. returns (net,sell second,why)"""
    px=px or D.ask[k,s]; last=last or 23100
    hold=clock if exp else 5400; end=min(s+hold,last-1)
    if end<=s+3: return np.nan,s,'none'
    b=D.bid[k,s+1:end+1]; f=fsm(D)[s:end+1]*(1 if ce else -1); n=np.arange(1,len(b)+1); pk=np.maximum(np.maximum.accumulate(np.nan_to_num(b)),px); g=pk/px-1; r=b/px-1
    lp=np.maximum.accumulate(np.where(np.nan_to_num(b)>=pk,n,0)); give=(np.maximum.accumulate(f)-f)[1:]; tr=25. if exp else 40.
    if exp:
        fl=np.where(g>=.6,.7*g,np.where(g>=.15,np.maximum(.02,.2*g),-9)); e1=np.maximum.accumulate(np.nan_to_num(b)); pt=(e1/px-1>=.7)
        why=np.select([r<=-sl,pt&(b<=.92*e1),r<=np.maximum.accumulate(fl),(give>=tr)&~pt],[1,2,3,4],0)
        if clock>900: q=(n>=900)&(r<=0); why=np.where((why==0)&q,5,why)
    else:
        u=(g-.25)/.25; fl=np.where(g<.08,-9,np.where(n-lp>=120,np.maximum(.02,.55*g),np.where(g<.25,.02,np.where(g<.5,np.maximum(.02,g*(.45+.25*u)),.7*g))))
        why=np.select([r<=-sl,r<=np.maximum.accumulate(fl),give>=tr],[1,3,4],0)
    h=np.flatnonzero(why); j=h[0] if len(h) else len(b)-1; w=['TIME','SL','PREM','FLOOR','TRAIL','LATE0'][why[j]]
    q=s+1+j+1
    while q<B.N-1 and not D.bid[k,q]>0: q+=1
    return (D.bid[k,q]/px-1)*100-B.FEES,q,w
def sigs(D,exp,vmin=None,t0=None,t1=None):
    """seconds where the book's break holds (no pullback). [(i,'CE'/'PE')]"""
    f=pd.Series(fsm(D)); W,L=(600,150) if exp else (1200,1200); v=(f-f.shift(L)).values; hi=f.shift(1).rolling(W).max().values; lo=f.shift(1).rolling(W).min().values; f=f.values
    vm=vmin or (20 if exp else 40); a=(f>hi)&(v>=vm); b=(f<lo)&(-v>=vm); m=np.zeros(len(f),bool); m[t0 or 960:t1 or (20400 if exp else 21600)]=1
    return [(i,'CE' if a[i] else 'PE') for i in np.flatnonzero((a|b)&m)]
def pick(D,i,rr,itm=50,exp=None):
    sp=D.spot[i]; ks=[(abs(float(k.split('|')[3])-(sp-(itm if rr=='CE' else -itm))),k) for k in D.keys if k.endswith('|'+rr) and (exp is None or k.split('|')[2]==exp)]
    ks=[(d,k) for d,k in ks if d<=60 and D.ask[D.ix[k],i]>0 and D.age[D.ix[k],i]<=5]
    return D.ix[min(ks)[1]] if ks else None
def base():
    T=Q.t30(); E=Q.early(); y=pd.concat([E[(E.book=='c20_9y')],T[T.book=='c20_9y']]); d0=y.day.min()
    r=E[(E.book=='RAW')&(E.day<d0)&E.reason.astype(str).str.startswith('COUNCIL')]
    return pd.concat([r,y]).sort_values('t_in').reset_index(drop=True)
