"""Fifty ways to let paper signals into the live panel by the day's price path."""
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
W=['apex_edge','spot_orb45','c20_9s','edge_gate_trail','edge_bracket_only','m2.0_s0.5','sq_expand','ch_break','t28_st20','spot_pb45']
def day_mem(s,st):
    """Keeps, in the policy's own notebook, the index and straddle lines it has itself seen; returns the earlier days."""
    if st.get('day')!=s.day:
        if 'day' in st: st.setdefault('hist',[]).append((st['sp'],st['sq']))
        st['day']=s.day; st['today']={}
    st['sp'],st['sq']=clean(s.spot),clean(s.straddle); return st.get('hist',[])
def pol2(panel,fn,ex='own',stop=None):
    def m():
        st={}
        def p(s):
            H=day_mem(s,st)
            if stop is not None and s.pnl>=stop: return None
            for b in panel:
                for k,x in enumerate(s.sigs):
                    if x.book==b:
                        c=view(s,x.rr)
                        if not c.ok: continue
                        a=fn(s,x,c,st,H)
                        if a: return k,(a if isinstance(a,str) else ex)
        return p
    return m
def f_ylevels(s,x,c,st,H):
    if not H: return True
    q=c.g*H[-1][0]; h=q.max(); d=h-c.L; return not(0<=d<.12*c.em)
def f_pclose(s,x,c,st,H): return True if c.gap is None else c.L>c.p[0]-c.gap
def f_ybreak(s,x,c,st,H):
    if not H: return True
    q=c.g*H[-1][0]; return c.L>np.median(q)
def f_normvol(s,x,c,st,H):
    a=[np.std(np.diff(h[0][max(0,c.n-31):c.n])) for h in H[-10:] if len(h[0])>c.n+2]
    return len(a)<3 or c.n<8 or np.std(c.d[-30:])>=.9*np.median(a)
def px(s,c,i): m=min(i//60,c.n-1); return c.p[m]
def f_confirm(s,x,c,st,H):
    a=[c.L-px(s,c,o.i) for o in s.recent if o.rr==x.rr and s.t-o.i>=120]; return len(a)>=3 and np.mean(np.array(a)>0)>.5
def f_oppfail(s,x,c,st,H):
    a=[c.L-px(s,c,o.i) for o in s.recent if o.rr!=x.rr and s.t-o.i>=120]; return len(a)<2 or np.mean(np.array(a)>0)>=.5
def f_losslevel(s,x,c,st,H):
    for m in s.mine:
        if m.r<=0 and m.rr==x.rr and c.L<px(s,c,m.i): return False
    return True
def f_lossext(s,x,c,st,H):
    l=[m for m in s.mine if m.r<=0]
    if not l: return True
    k=l[-1].o//60; q=c.p[min(k,c.n-1):]; return abs(q[-1]-q[0])>.12*c.em if len(q) else False
def f_giveback(s,x,c,st,H):
    q=c.raw-c.raw[0]; k=np.argmax(np.abs(q)); return not(abs(q[k])>.5*c.q[0] and abs(q[-1])<.5*abs(q[k]))
def f_dayspent(s,x,c,st,H): return c.R<.9*c.q[0]
def f_regime(s,x,c,st,H):
    t=abs(c.eff(60))>.12; return x.book in (('c20_9s','ch_break','m2.0_s0.5','spot_orb45','sq_expand') if t else ('apex_edge','spot_pb45','edge_gate_trail','edge_bracket_only','spot_orb45'))
def f_exitpath(s,x,c,st,H): return 'own' if c.eff(30)>.1 else 'sell +10'
def f_exitvol(s,x,c,st,H): return 'own' if np.std(c.d[-30:])*375**.5/c.em>.8 else 'sell +8'
def f_vote(s,x,c,st,H): return sum([g_or_notagainst(c),g_twap(c),g_open(c),g_room(c),g_st5fall(c),c.mv(15)>0,g_used(c),g_mid(c),g_recovered(c)])>=6
def f_tfs(s,x,c,st,H): return sum(c.mv(w)>0 for w in (5,15,30,60))>=3
def f_firsthour(s,x,c,st,H):
    if c.n<60: return True
    a=c.p[:60]; e=(a[-1]-a[0])/np.abs(np.diff(a)).sum(); return e>.08 if abs(e)>.08 else True
def f_heldside(s,x,c,st,H): 
    m=np.cumsum(c.p)/np.arange(1,c.n+1); return (c.p[-30:]>m[-30:]).mean()>.6
def f_stretch(s,x,c,st,H): f=(c.L-c.p[0])/(c.q[0]*(c.n/375)**.5+1e-6); return f<1.2
def f_beatdecay(s,x,c,st,H): return c.n>20 and abs(c.mv(30))>max(0,c.q[max(0,c.n-31)]-c.q[-1])
def f_alive(s,x,c,st,H): return min(c.n-1-np.argmax(c.p),c.n-1-np.argmin(c.p))<=30
def f_ceiling(s,x,c,st,H):
    t=np.where(c.p[:-3]>c.hi-.04*c.em)[0]; return not(c.hi-c.L<.12*c.em and len(t)>0 and t[-1]-t[0]>20)
def states(c): return (int(c.L>c.p.mean()),int(c.mv(15)>0),int(c.L>c.p[0]))
def learn(s,st,key,look):
    """every finished paper trade files its result under the path state it was born in"""
    T=st['today']; n=T.get('n',0); B=st.setdefault('B',[]) 
    for t in s.done[n:]:
        c=view_at(s,t.rr,t.i//60)
        if c is not None: B.append((s.day,key(c),max(-15,min(15,t.r))))
    T['n']=len(s.done)
def view_at(s,rr,m):
    k=(s.day,m,rr)
    if k not in _C: _C[k]=V(s.spot[:m],s.straddle[:m],rr,s.facts.get('gap'))
    c=_C[k]; return c if c.ok else None
def f_learned(s,x,c,st,H):
    learn(s,st,states,None); k=states(c); D=st.setdefault('D',{})
    n=st.get('used',0)
    for d,q,r in st['B'][n:]: a=D.setdefault(q,[0,0]); a[0]+=r; a[1]+=1
    st['used']=len(st['B']); a=D.get(k,[0,0]); return a[1]<100 or a[0]/a[1]>-.2
def f_todaystate(s,x,c,st,H):
    learn(s,st,states,None); k=states(c); a=[r for d,q,r in reversed_today(st,s.day) if q==k]; return len(a)<8 or np.mean(a)>0
def reversed_today(st,day):
    o=[]
    for z in reversed(st['B']):
        if z[0]!=day: break
        o.append(z)
    return o
def f_knn(s,x,c,st,H):
    """five most similar earlier mornings: did the index go the signal's way in the next hour"""
    C=[]
    w=min(60,c.n); a=(c.p[-w:]-c.p[-w])/c.em
    for h in H:
        for g in (1,-1):
            for sh in (0,):
                q=g*h[0]
                if len(q)<c.n+30: continue
                b=(q[c.n-w:c.n]-q[c.n-w])/h[1][c.n-1]; C.append((np.abs(a-b).mean(),q[min(len(q)-1,c.n+60)]-q[c.n-1]))
    if len(C)<10: return True
    C.sort(); return np.mean([z[1]>0 for z in C[:5]])>=.5
def f_ranged(s,x,c,st,H):
    """how far the average remembered day still runs from here"""
    a=[(np.ptp(h[0])/h[1][0]) for h in H[-15:] if len(h[0])>200]; return len(a)<3 or c.R/c.q[0]<.85*np.median(a)
def f_magnet(s,x,c,st,H): r=(c.raw[-1]+25)%50-25; return abs(r)>7
def f_drift(s,x,c,st,H): return len(H)<2 or c.L>c.g*H[-2][0][-1]
def f_or_pend(s,x,c,st,H): return c.n>=30 and g_or_notagainst(c)
def f_strgap(s,x,c,st,H):
    if c.n<16: return True
    return c.q[-1]<=c.q[:15].mean()*(1-.35*(c.n/375)) or c.mv(15)>0
def f_midhalf(s,x,c,st,H): return c.n<60 or c.L>(c.p[:c.n//2].max()+c.p[:c.n//2].min())/2
F2={k[2:]:v for k,v in list(globals().items()) if k.startswith('f_')}
def G(g): return lambda s,x,c,st,H: g(c)
def g_awake(c): return c.n<=30 or np.ptp(c.p[-15:])>=.2*c.em
def g_strlive(c): return c.n<=30 or np.std(np.diff(c.q[-10:]))>=np.std(np.diff(c.q))
def g_bigmin(c): return np.abs(c.d[-10:]).max()>=1.6*c.v
def g_notrun(c): return (c.d[-3:]>0).sum()<=1
def g_noaccel(c): return c.n<=20 or not(c.mv(5)/5>c.mv(20)/20>0)
def g_minrev(c): return c.n<34 or not g_persist(c)
def g_noknife(c): return not g_turn(c)
def g_trendnow(c): return c.n>15 and c.mv(15)>0
NEW={k[2:]:v for k,v in list(globals().items()) if k.startswith('g_') and k[2:] in ('awake','strlive','bigmin','notrun','noaccel','minrev','noknife','trendnow')}

def AND(*fs): return lambda s,x,c,st,H: all(f(s,x,c,st,H) for f in fs)
N_=G(g_or_notagainst)
TAIL=" Otherwise as all here: listens to ten books in this order (Pullback, Opening range, c20_9s, edge_gate_trail, edge_bracket_only, m2.0_s0.5, sq_expand, ch_break, t28_st20, spot_pb45), one trade at a time, the book's own exit unless said, and stops for the day once ahead 10 %."
T=[
("cheaper than its half-hour peak",G(g_strspike),"Buy only when the straddle is at least 1.5 % below its highest value of the last 30 minutes."),
("first hour names the side",f_firsthour,"After 10:15, if the first hour moved clearly one way (net move over 8 % of all the minute steps added up), take only that side; if it did not, take both."),
("day's move not yet spent",f_dayspent,"Buy only while the day's high-to-low distance is under 90 % of the opening straddle."),
("shut when a big move is handed back",f_giveback,"No more buying while the index, having gone over half the opening straddle from the open, has given back more than half of it."),
("never against the opening range",N_,"After 09:30 refuse a call when the index is below the first 15 minutes' low and a put when it is above their high."),
("market still making extremes",f_alive,"Buy only if a new day high or day low was made in the last 30 minutes."),
("do not chase",G(g_nochase),"Refuse if the index already ran the signal's way more than 1.5 normal moves in 3 minutes or 2 normal moves in 10 minutes."),
("ceiling already tested",f_ceiling,"Refuse when the index is just under a day extreme that was touched at two times more than 20 minutes apart."),
("not at a sprint",G(g_noaccel),"Refuse when the last 5 minutes run the signal's way faster per minute than the last 20."),
("off the round number",f_magnet,"Refuse when the index is within 7 points of a multiple of 50."),
("no fresh turn against the drift",G(g_noknife),"Refuse a signal that rides a 5-minute turn against the 15 minutes before it."),
("not stretched for the hour",f_stretch,"Refuse when the index is already further from the open, the signal's way, than 1.2 times the move the opening straddle allows for the time passed."),
("no rebuying at a worse level",f_losslevel,"After a losing trade, buy that same side again only when the index is at or beyond the level where the losing trade was bought."),
("after a loss wait for movement",f_lossext,"After a losing trade wait until the index is 12 % of the straddle away from where that trade ended."),
("premium just fell",G(g_st5fall),"Buy only when the straddle fell at least half a percent in the last 5 minutes."),
("premium below its own decay line",f_strgap,"Buy only if the straddle is below a steady decline from its opening average (35 % over the day), or if the index moved the signal's way over 15 minutes."),
("better half of the earlier day",f_midhalf,"After 10:15 a call needs the index above the middle of the first half of the day so far, a put below it."),
("stronger steps on the side",G(g_downvol),"Over 45 minutes the squared steps the signal's way must exceed those against it by 10 %."),
("yesterday's high or low ahead",f_ylevels,"Refuse when yesterday's high (for a call) or low (for a put) lies ahead within 12 % of the straddle."),
("no lull",G(g_nolull),"Buy only if the last hour's high-to-low distance is at least 30 % of the straddle."),
("room to the next hundred",G(g_room),"Buy only with more than 30 points left to the next multiple of 100 on the signal's side."),
("calm open days only",G(g_quietopen),"Buy only if the first 15 minutes covered less than 30 % of the straddle."),
("index moving more than options charge",G(g_real),"Buy only when the last hour's minute steps, scaled to a day, exceed 80 % of the straddle."),
("the other side's signals are failing",f_oppfail,"With two or more opposite signals 2 to 15 minutes old, buy only if the index went against at least half of them."),
("as lively as this time of other days",f_normvol,"Buy only if the last half hour's steps are at least 90 % of the usual size at this time over the last ten days."),
("outside the first 15 minutes",G(g_or15),"Buy calls only above the first 15 minutes' high and puts only below their low."),
("out of the busiest price zone",G(g_value),"Buy only when the index has left, the signal's way, the price band where it spent most minutes today."),
("minutes that do not follow each other",G(g_minrev),"Refuse when the last hour's minute steps tend to repeat their direction."),
("buy the pause",G(g_notrun),"Buy only if at most one of the last three minutes moved the signal's way."),
("exit chosen by trend",f_exitpath,"If the index trended the signal's way for 30 minutes (net over 10 % of total steps) keep the book's own exit, else sell at +10 %."),
("exit chosen by liveliness",f_exitvol,"If half-hour steps scaled to a day exceed 80 % of the straddle keep the book's own exit, else sell at +8 %."),
("three of four clocks agree",f_tfs,"At least three of the 5, 15, 30 and 60 minute moves must point the signal's way."),
("held the right side of the average",f_heldside,"The index must have been on the signal's side of its running day average for over 60 % of the last 30 minutes."),
("signals already proved by the index",f_confirm,"Needs three or more same-side signals 2 to 15 minutes old, most of them with the index now in their favour."),
("just crossed a fifty",G(g_cross50),"Buy only if the index crossed a multiple of 50 the signal's way in the last 10 minutes."),
("right side of the day's average",G(g_twap),"Calls only above the average index level of the day, puts only below."),
("fast average over slow",G(g_ema),"The 9-minute average must be on the signal's side of the 21-minute average."),
("straight half hour",G(g_fit),"The last 30 minutes must fit a straight line the signal's way (correlation above 0.5)."),
("squeeze then release",G(g_squeeze),"A quarter hour narrower than 18 % of the straddle, then five minutes the signal's way."),
("turn from the day's extreme",G(g_vturn),"The opposite day extreme was made 5 to 60 minutes ago and a third of the day's range has been won back."),
("awake quarter hour",G(g_awake),"After 09:45 buy only if the last 15 minutes covered at least 20 % of the straddle."),
("path states that have paid",f_learned,"Sorts every finished paper trade by average side, 15-minute direction and side of the open; refuses a state whose running average is worse than -0.2 % after 100 trades."),
("COMBI vote of nine readings",f_vote,"At least six of nine: not against the opening range, right side of average, of open, of mid-range, room to the hundred, premium just fell, 15-minute move with it, range under 70 % of the straddle, last push against it won back."),
("COMBI lively or turning",lambda s,x,c,st,H:g_real(c) or g_vturn(c),"Either the index moves more than options charge (80 % rule) or it is turning from the day's extreme."),
("COMBI opening range and first hour",AND(N_,f_firsthour),"Not against the opening range and not against a clear first hour."),
("COMBI opening range and move not spent",AND(N_,f_dayspent),"Not against the opening range, and the day's range still under 90 % of the opening straddle."),
("COMBI opening range and no worse rebuy",AND(N_,f_losslevel),"Not against the opening range, and after a loss the same side only at or beyond the lost trade's index level."),
("COMBI better half and no worse rebuy",AND(f_midhalf,f_losslevel),"On the better half of the earlier day, and after a loss the same side only at or beyond the lost trade's index level."),
("COMBI opening range and cheaper premium",AND(N_,G(g_strspike)),"Not against the opening range, and the straddle 1.5 % or more below its half-hour peak."),
("COMBI opening range and awake",AND(N_,G(g_awake)),"Not against the opening range, and the last 15 minutes covered at least 20 % of the straddle."),
]
MECHS=[dict(name=n,how=h+TAIL,make=pol2(W,f,"own",10)) for n,f,h in T]
