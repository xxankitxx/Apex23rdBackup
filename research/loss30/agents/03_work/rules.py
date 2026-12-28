"""One-second rebuild of the two 12-minute entries with my ideas 2 to 6. py rules.py A B (days range)"""
import sys,math,pickle,numpy as np; sys.path.insert(0,'D:/ApexOptions/research/shadow30/agents/03_work'); sys.dont_write_bytecode=True
from sim import Day,B,N_,sec,S0
def fair(s,i,d,K,k):
    """% the ask at i+1 stands above the price that Nifty's move of the last 60 s justifies"""
    L=s.D.ltp; j=i-60; o=s.opt.get(('PE' if d>0 else 'CE',K)); a,b=s.D.bid[k,j],s.D.ask[k,j]; m0=(a+b)/2 if a>0 and b>0 else L[k,j]
    if o is None or not(L[o,j]>0 and m0>0): return None
    F=K+(m0-L[o,j])*d; sd=max(1,(max(m0,L[o,j])-abs(m0-L[o,j])/2)*2.5066); z=(F-K)*d/sd; de=N_(z); g=math.exp(-z*z/2)/2.5066/sd; dF=(s.sp[i]-s.sp[j])*d
    T=max(5.,(s.dte*1440+930-(j/60+540))) ; tv=m0-max(0,(F-K)*d); v=m0+de*dF+.5*g*dF*dF-tv/(2*T); return 100*(s.D.ask[k,i+1]/v-1) if v>0 else None
def pair(s,i,K):
    a,b=s.opt.get(('CE',K)),s.opt.get(('PE',K)); L=s.D.ltp
    if a is None or b is None or not min(L[a,i],L[b,i],L[a,i-60],L[b,i-60])>0: return None
    return 100*((L[a,i]+L[b,i])/(L[a,i-60]+L[b,i-60])-1)
def leave(s,k,i,d,early=0,rev=0,trail=12.,lock=True):
    e=s.D.ask[k,i+1]; hi=min(s.flat,s.n-3); x=s.sp[i+1:hi]*d; b=np.maximum.accumulate(x); n=len(x)
    if rev: H,L=s.hilo(rev); q=(x<(L if d>0 else -H)[i+1:hi]) if d>0 else (x<-H[i+1:hi]); a=np.flatnonzero(q); return i+1+min(int(a[0]) if len(a) else n,n-1),b,x
    q=b-x>=trail-1e-9
    if early: q=q|((x[0]-x>=early-1e-9)&(b-x[0]<5))
    a=np.flatnonzero(q); a=int(a[0]) if len(a) else n
    if lock:
        P=s.D.ltp[k,i+1:hi]; pk=np.maximum.accumulate(np.where(P>0,P,0)); z=np.flatnonzero((pk>=e*1.18)&(P<=pk*.9)&(P>0))
        if len(z): a=min(a,int(z[0]))
    return i+1+min(a,n-1),b,x
def deal(s,i,d,**kw):
    c=s.pick(i,d)
    if c is None: return None
    K,k=c; e=s.D.ask[k,i+1]
    if not e>0 or i+3>=s.flat: return None
    j,b,x=leave(s,k,i,d,**kw); q=j+1
    while q<s.n-1 and not s.D.bid[k,q]>0: q+=1
    m=lambda t:(s.D.bid[k,t]+s.D.ask[k,t])/2
    return dict(i=i,d=d,K=K,q=q,cost=(s.D.bid[k,q]/e-1)*100-B.FEES,before=(m(q)/m(i+1)-1)*100 if s.D.bid[k,i+1]>0 and s.D.ask[k,q]>0 else np.nan,best=b[j-i-1]*d,pts=(s.sp[q]-s.sp[i+1])*d,dte=s.dte)
def run(s,ext,rest=0,dear=None,up=None,**kw):
    H,Lw=s.hilo(720); sp=s.sp; out=[]; rt=sw=None; i=S0+660; free=0
    while i<s.end:
        d=0
        if not np.isfinite(H[i]) or s.age[i]>5: rt=None; i+=1; continue
        x=sp[i]
        if rt:
            r=(x-rt[1])*rt[0]
            if r<-3 or i-rt[2]>300: rt=None
            elif not rt[3]: rt[3]=r>=5; i+=1; continue
            elif r<=2: d=rt[0]; rt=None
            else: i+=1; continue
        if not d:
            b=1 if x>H[i] else -1 if x<Lw[i] else 0
            if b and sw and sw[0]==b and (x-sw[1])*b<=0: b=0
            if b and ext: rt=[b,H[i] if b>0 else Lw[i],i,False]
            if not b or ext: i+=1; continue
            d=b
        if i<free: i+=1; continue
        if dear is not None or up is not None:
            c=s.pick(i,d); v=None if c is None else fair(s,i,d,*c) if dear is not None else pair(s,i,c[0])
            if v is not None and (v>dear if dear is not None else v<=up): i+=1; continue
        r=deal(s,i,d,**kw)
        if r is None: i+=1; continue
        out.append(r); sw=(d,r['best']); rt=None; i=r['q']+(2 if not kw.get('rev') else 1); free=r['q']+rest*60
        if kw.get('rev'): sw=None
    return out
S=[('0 base','as today',{})]+[('2 price check',f'{x} %',dict(dear=x)) for x in(0,1,2)]+[('3 early stop',f'{x} pts',dict(early=x)) for x in(4,6,8)]+[('4 stop and reverse',f'{x} min',dict(rev=x*60)) for x in(6,12,24)]+[('5 rest',f'{x} min',dict(rest=x)) for x in(5,10,20)]+[('6 pair rising',f'{x} %',dict(up=x)) for x in(0,.3,.6)]
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); out={};ctl=[]
    for day in B.days()[a:b]:
        s=Day(day)
        for ext in(5,0):
            for n,t,k in S:
                if n[0]=='4' and ext: continue
                out[(n,t,ext,day)]=run(s,ext,**k) if day!='2026-12-03' else []
        r=np.random.default_rng(int(day.replace('-',''))); 
        for i in r.integers(S0+660,s.end-60,60):
            d=int(r.choice([-1,1]))
            if s.age[i]>5: continue
            for n,t,k in S:
                if n[0] in'034':
                    z=deal(s,int(i),d,**k)
                    if z: ctl.append((day,n,t,z['cost'],z['before'],z['pts']))
    pickle.dump((S,out,ctl),open(f'res_{a}.pkl','wb')); print(len(out))
