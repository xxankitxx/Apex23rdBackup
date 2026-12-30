import numpy as np
def clean(a):
    a=np.asarray(a,float); ok=~np.isnan(a)
    if not ok.any(): return np.zeros(0)
    i=np.where(ok,np.arange(len(a)),-1); i=np.maximum.accumulate(i); i[i<0]=np.argmax(ok); return a[i]
class V:
    """The day so far seen from the signal's side: p rises when the index moves the signal's way. n complete minutes."""
    def __init__(c,spot,strad,rr,gap=None):
        c.g=1 if rr=='CE' else -1; raw=clean(spot); c.raw=raw; c.p=c.g*raw; c.q=clean(strad); c.n=n=len(raw)
        c.ok=n>=6 and len(c.q)==n
        if not c.ok: return
        c.d=np.diff(c.p); c.v=np.std(c.d)+1e-6; c.em=c.q[-1]; c.L=c.p[-1]; c.hi=c.p.max(); c.lo=c.p.min(); c.R=c.hi-c.lo+1e-6; c.gap=None if gap is None else c.g*gap
    def mv(c,w): return c.L-c.p[max(0,c.n-1-w)]
    def z(c,w): w=min(w,c.n-1); return c.mv(w)/(c.v*w**.5)
    def eff(c,w): w=min(w,c.n-1); return c.mv(w)/(np.abs(c.d[-w:]).sum()+1e-6)
    def st(c,w): return 100*(c.q[-1]/c.q[max(0,c.n-1-w)]-1)
def ema(x,n):
    k=2/(n+1); y=x[0]
    for u in x[1:]: y+=k*(u-y)
    return y
def orx(c,w): return c.p[:w].max(),c.p[:w].min()
# ---- gates: True = let the signal in
def g_or15(c): h,l=orx(c,15); return c.n>15 and c.L>h
def g_or30(c): h,l=orx(c,30); return c.n>30 and c.L>h
def g_or_notagainst(c): h,l=orx(c,15); return c.n<=15 or c.L>=l
def g_orretest(c):
    if c.n<=20: return False
    h,l=orx(c,15); w=h-l+1e-6; q=c.p[15:]; k=np.argmax(q>h+.1*w); return q[k]>h+.1*w and abs(c.L-h)<=.35*w and (q[k:]<h+.1*w).any()
def g_failed(c):
    if c.n<=20: return False
    h,l=orx(c,15); q=c.p[15:]; return q.min()<l and c.L>l and len(q)-np.argmin(q)<=60
def g_open(c): return c.L>c.p[0]
def g_twap(c): return c.L>c.p.mean()
def g_wake(c): return c.n>30 and np.std(c.d[-10:])>1.05*np.std(c.d[-30:])
def g_squeeze(c): return c.n>25 and (np.ptp(c.p[-20:-5])<.18*c.em) and c.mv(5)>0
def g_mom15(c): return c.n>15 and c.z(15)>.5
def g_eff30(c): return c.n>20 and c.eff(30)>.15
def g_shallow(c):
    k=np.argmax(c.p); 
    if k<8: return False
    leg=c.p[k]-c.p[:k].min(); return leg>.15*c.em and .1<=(c.p[k]-c.L)/leg<=.5
def g_newhi30(c): return c.n>30 and c.L>=c.p[-31:-1].max()-.5*c.v
def g_st5fall(c): return c.st(5)<=-.5
def g_st15rise(c): return c.n>15 and c.st(15)>0
def g_stcheap(c): return c.q[-1]<=np.quantile(c.q,.1)
def g_real(c): return np.std(c.d[-60:])*375**.5/c.em>.8
def g_used(c): return c.R/c.em<.7
def g_bigday(c): return c.R/c.em>.6
def g_room(c): r=c.raw[-1]%100; r=100-r if c.g>0 else r; return r>30
def g_cross50(c):
    if c.n<12: return False
    a,b=c.raw[-11],c.raw[-1]; return int(a//50)!=int(b//50) and (b-a)*c.g>0
def g_fewcross(c): x=np.sign(c.p-c.p.mean()); return (np.diff(x)!=0).sum()<=max(3,c.n/20)
def g_fresh(c): return c.n-1-np.argmax(c.p)<=15
def g_vturn(c): k=np.argmin(c.p); a=c.n-1-k; return 5<=a<=60 and (c.L-c.lo)/c.R>.33 and c.R>.25*c.em
def g_dbl(c):
    if c.n<40: return False
    k=np.argmin(c.p); t=.12*c.R; near=np.where(c.p<=c.lo+t)[0]; return near[-1]-near[0]>=12 and c.n-1-near[-1]>=3 and c.L>c.lo+.2*c.R
def g_ema(c): return ema(c.p[-60:],9)>ema(c.p[-60:],21)
def g_fit(c):
    q=c.p[-30:]; x=np.arange(len(q)); r=np.corrcoef(x,q)[0,1]; return r>.5
def g_calm(c): return np.abs(c.d[-10:]).max()<1.6*c.v
def g_thrust(c): return c.d[-1]>.5*c.v
def g_nochase(c): return c.mv(3)<1.5*c.v*3**.5 and c.mv(10)<2*c.v*10**.5
def g_steps(c): return c.n>=30 and c.p[-10:].min()>c.p[-20:-10].min()>c.p[-30:-20].min()
def g_inside(c):
    if c.n<30: return False
    a,b=c.p[-25:-10],c.p[-10:-2]; return b.max()<=a.max() and b.min()>=a.min() and c.p[-2:].max()>b.max()
def g_mid(c): return c.L>(c.hi+c.lo)/2
def g_gap(c):
    if c.gap is None: return True
    return c.L-c.p[0]>=0 if c.gap>0 else (c.L-c.p[0])>0 or c.L-c.p[0]>-.1*c.em and c.mv(15)>0
def g_hour(c): return c.n<=60 or (c.p[59]-c.p[0])>0
def g_nolull(c): return np.ptp(c.p[-60:])>=.3*c.em*min(1,(c.n/60))
def g_persist(c): 
    if c.n<34: return False
    return (lambda e:np.corrcoef(e[:-1],e[1:])[0,1])(c.d[-60:])>-.05
def g_diverge(c): return c.mv(10)>0 and c.st(10)>-.3
def g_leg(c):   # zigzag
    t=.12*c.em; piv=[]; ext=c.p[0]; up=None; e=ext
    for x in c.p:
        if up is None:
            if abs(x-ext)>t: up=x>ext; piv.append(ext); e=x
        elif up:
            if x>e: e=x
            elif e-x>t: piv.append(e); up=False; e=x
        else:
            if x<e: e=x
            elif x-e>t: piv.append(e); up=True; e=x
    c.up=up; c.piv=piv; return bool(up)
def g_struct(c): g_leg(c); q=c.piv; return len(q)>=3 and q[-1]>q[-3] and c.L>q[-1]
def g_turn(c): return c.n>20 and c.p[-6]-c.p[-21]<0 and c.mv(5)>.3*c.v*5**.5
def g_value(c):
    h,e=np.histogram(c.p,bins=max(6,min(30,int(c.R/10)+1))); k=np.argmax(h); return c.L>e[k+1]
def g_band(c): f=(c.L-c.p[0])/c.em; return .05<f<.6
def g_vr(c):
    if c.n<40: return False
    q=c.p[-90:]; return np.var(q[5:]-q[:-5])/(5*np.var(np.diff(q))+1e-6)>1
def g_recovered(c):
    if c.n<20: return False
    q=c.p[-35:]; m5=q[5:]-q[:-5]; k=np.argmin(m5); return m5[k]<0 and c.L>=q[k]-.1*c.v
def g_strcalm(c): return c.n>30 and np.std(np.diff(c.q[-10:]))<np.std(np.diff(c.q))
def g_strdecayslow(c): return c.n>30 and c.st(30)>-1
def g_accel(c): return c.n>20 and c.mv(5)/5>c.mv(20)/20>0
def g_quietopen(c): h,l=orx(c,15); return (h-l)<.3*c.em
def g_oppfar(c): return c.n-1-np.argmin(c.p)>=20
def g_sqday(c): return c.n>30 and np.ptp(c.p[-15:])<.2*c.em
def g_notmidchop(c): f=(c.L-c.lo)/c.R; return f>.65 or f<.2
def g_last3(c): return (c.d[-3:]>0).sum()>=2
def g_skew(c): return (c.d[-30:]>0).mean()>.53
def g_downvol(c): a=c.d[-45:]; return (a[a>0]**2).sum()>1.1*(a[a<0]**2).sum()
def g_wideor(c): h,l=orx(c,30); return c.n>30 and h-l>.4*c.em
def g_strspike(c): return c.q[-1]<c.q[-30:].max()*.985
def g_dip(c): return c.L>c.p[0] and c.mv(5)<0
def g_breakhour(c): return c.n>65 and c.L>c.p[-61:-6].max()
GATES={k[2:]:v for k,v in list(globals().items()) if k.startswith('g_')}
GATES.pop('leg')
_C={}
KEEP=False
def view(s,rr):
    k=(s.day,s.min,rr)
    if not KEEP and _C.get('d')!=s.day: _C.clear(); _C['d']=s.day
    if k not in _C: _C[k]=V(s.spot,s.straddle,rr,s.facts.get('gap'))
    return _C[k]
def pol(panel,gate,ex='own',stop=None,maxloss=None):
    def m():
        memo={}
        def p(s):
            if stop is not None and s.pnl>=stop: return None
            for b in panel:
                for k,x in enumerate(s.sigs):
                    if x.book==b:
                        c=view(s,x.rr)
                        if not c.ok: continue
                        y=c.__dict__.get(gate)
                        if y is None: y=c.__dict__[gate]=bool(gate(c))
                        if y: return k,ex
        return p
    return m
