from core import *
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
import core; _C=core._C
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
CO={'A notag+real':AND(N_,G(g_real)),'A notag+alive':AND(N_,f_alive),'A notag+mom':AND(N_,G(g_trendnow)),'A notag+hour':AND(N_,f_firsthour),'A notag+spent':AND(N_,f_dayspent),'A notag+awake':AND(N_,G(g_awake)),'A notag+awake+loss':AND(N_,G(g_awake),f_losslevel),'A notag+room':AND(N_,G(g_room)),'A midhalf+awake':AND(f_midhalf,G(g_awake)),'A real|vturn':lambda s,x,c,st,H:g_real(c) or g_vturn(c),'A notag+strlive':AND(N_,G(g_strlive)),'A hour+awake':AND(f_firsthour,G(g_awake)),'A notag+notrun':AND(N_,G(g_notrun)),'A mom+fall':AND(G(g_trendnow),G(g_st5fall)),'A notag+hour+awake':AND(N_,f_firsthour,G(g_awake)),'A alive+awake':AND(f_alive,G(g_awake))}
ALL={**{k:G(v) for k,v in GATES.items()},**{k:G(v) for k,v in NEW.items()},**F2,**CO,'--none':lambda *a:True}
