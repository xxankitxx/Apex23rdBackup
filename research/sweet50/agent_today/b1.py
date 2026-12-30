from core import *
def o75(m,s,x,b): return b and s.min>=60 and b.n>=4 and b.wr>=.75 and b.wr
def top2(m,s,x,b):
    if s.min<45: return None
    if 'p' not in m.mem: m.mem['p']=[q.name for q in m.top(lambda q:q.sum,m.asof(2700),lambda q:q.n>=2 and q.wr>=.75)[:2]]
    m.mem['p']=[q for q in m.mem['p'] if m.T[q].wr>=.75 or m.T[q].sum>=80]
    return x.book in m.mem['p'] and b.sum
def up80(m,s,x,b): return b and b.sum>=80 and b.sum
def perfect(m,s,x,b): return b and b.n>=2 and b.w==b.n and b.n+b.sum/1000
def shrink(m,s,x,b): return b and (b.w+4)/(b.n+8)>=.6 and (b.w+4)/(b.n+8)
def wil(b):
    p,n,z=b.wr,b.n,1.; return (p+z*z/2/n-z*math.sqrt(p*(1-p)/n+z*z/4/n/n))/(1+z*z/n)
def wilson(m,s,x,b): return b and wil(b)>=.6 and wil(b)
def dec(m,s,b,hl=1800): return sum(y.r*.5**((s.t-y.o)/hl) for y in b.tr)
def decay(m,s,x,b):
    if not b: return None
    v=dec(m,s,b); return v>10 and sum(dec(m,s,q)>v for q in m.T.values())<3 and v
def streak3(m,s,x,b): return b and b.n>=3 and all(r>0 for r in b.rs[-3:]) and b.sum
def halfhour(m,s,x,b):
    t=s.t//1800*1800; T=m.asof(t); return t and x.book in [q.name for q in m.top(lambda q:q.sum,T)[:3]] and b.sum
def hourly1(m,s,x,b):
    t=s.t//3600*3600; T=m.asof(t); return t and x.book in [q.name for q in m.top(lambda q:q.sum,T)[:1]]
def leader(m,s,x,b): return s.min>=30 and b and b.n>=2 and b.sum>=max(q.sum for q in m.T.values())
def laggard(m,s,x,b): return b and b.n>=3 and b.w==0 and -b.sum
def pf(m,s,x,b):
    if not b or b.n<3: return None
    g=sum(r for r in b.rs if r>0); l=-sum(r for r in b.rs if r<0); return g>3*max(l,3) and g/max(l,3)
def tstat(m,s,x,b):
    if not b or b.n<3: return None
    v=b.avg/(st.stdev(b.rs)+3)*math.sqrt(b.n); return v>1.7 and v
def newhigh(m,s,x,b): return b and b.n>=4 and b.sum>=b.hi and b.lo<-10 and b.sum
def comeback(m,s,x,b): return b and b.lo<=-20 and b.sum>0 and b.sum
def gentle(m,s,x,b): return b and b.n>=3 and min(b.rs)>-6 and b.sum>10 and b.sum
def last30(m,s,x,b):
    r=[y.r for y in b.tr if y.o>s.t-1800] if b else []; return len(r)>=2 and min(r)>0 and sum(r)
def quick(m,s,x,b):
    r=[y for y in b.tr if y.r>8 and y.o-y.i<=300] if b else []; return len(r)>=2 and len(r)
def sidebook(m,s,x,b):
    r=[y.r for y in b.tr if y.rr==x.rr] if b else []; return len(r)>=2 and min(r)>0 and sum(r)
def ucb(m,s,x,b):
    if len(m.done)<50 or not b: return None
    f=lambda q:q.wr-.5/math.sqrt(q.n)
    return f(b)>=sorted((f(q) for q in m.T.values()),reverse=True)[1] and f(b)
def cut(m,s,x,b):
    if s.min<60: return None
    alive=set(q.name for q in m.asof(1800).values())
    for t in range(3600,s.t+1,1800):
        T=m.asof(t); L=[q.name for q in m.top(lambda q:q.sum,T) if q.name in alive]; alive=set(L[:max(3,len(L)//2)])
    return x.book in alive and b.sum
def second(m,s,x,b): return b and b.n==1 and b.last>=15 and b.last
def climb(m,s,x,b):
    if s.min<60 or not b: return None
    r=lambda T:{q.name:i for i,q in enumerate(m.top(lambda q:q.sum,T))}
    if 'c' not in m.mem or m.mem['c'][0]!=s.t//600:
        t=s.t//600*600; A=r(m.asof(t-1800)); Z=r(m.asof(t)); m.mem['c']=(s.t//600,sorted(((A[q]-Z[q],q) for q in Z if q in A),reverse=True)[:3])
    return next((g for g,q in m.mem['c'][1] if q==x.book),None)
def persist(m,s,x,b):
    t=s.t//1800*1800
    if t<5400: return None
    return all(x.book in [q.name for q in m.top(lambda q:q.sum,m.asof(u))[:10]] for u in (t,t-1800,t-3600)) and b.sum
def sprt(m,s,x,b):
    if not b: return None
    v=0; seat=False
    for r in b.rs:
        v+=math.log(1.5) if r>0 else -math.log(1.5)
        if v>=1.2: seat=True
        if v<=0: seat=False; v=0
    return seat and v
def gapone(m,s,x,b):
    L=m.top(lambda q:q.sum)[:2]; return len(L)>1 and L[0].name==x.book and L[0].sum>=1.5*max(L[1].sum,10) and L[0].sum
def sparse(m,s,x,b): return b and b.n>=2 and b.n<=s.min/60 and b.wr>=.75 and b.sum
def fatigue(m,s,x,b): return b and b.n in(1,2) and b.w==b.n and 5<b.sum<25 and b.sum
def beatpair(m,s,x,b):
    p=sum(m.T[q].sum for q in PAIR if q in m.T); return b and b.n>=3 and b.wr>=.6 and b.sum>max(p,20) and b.sum
def rising(m,s,x,b): r=b.rs[-3:] if b else []; return len(r)==3 and r[0]<r[1]<r[2] and r[2]>5 and r[2]
def median(m,s,x,b): return b and b.n>=3 and st.median(b.rs)>8 and st.median(b.rs)
C=[(k,v) for k,v in dict(o75=o75,top2=top2,up80=up80,perfect=perfect,shrink=shrink,wilson=wilson,decay=decay,streak3=streak3,halfhour=halfhour,hourly1=hourly1,leader=leader,laggard=laggard,pf=pf,tstat=tstat,newhigh=newhigh,comeback=comeback,gentle=gentle,last30=last30,quick=quick,sidebook=sidebook,ucb=ucb,cut=cut,second=second,climb=climb,persist=persist,sprt=sprt,gapone=gapone,sparse=sparse,fatigue=fatigue,beatpair=beatpair,rising=rising,median=median).items()]
