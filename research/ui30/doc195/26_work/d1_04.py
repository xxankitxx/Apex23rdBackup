"""Agent 26 on agent 04, first part: counts from my own paths."""
from c import *
import statistics as st
T=[t for t in load() if t.acct]; U=[t for t in T if t.scr]; print(len(T),len(U))
def sp(t):
    s=t.r['spot']; a=t.i0-t.r['s0']; b=max(t.i1-1-t.r['s0'],a); cp=1 if t.r['rr']=='CE' else -1
    x=s[a:b+1].astype(float); ok=np.isfinite(x)&(x>0)
    if not ok[0] or not ok.any(): return None
    x=np.where(ok,x,np.nan); p=cp*(x-x[0]); return p[~np.isnan(p)]
L=[t for t in U if t.net<=0]; Wn=[t for t in U if t.net>0]
A=[t for t in L if t.m.max()<=0]; B=[t for t in L if t.m.max()>0 and t.g.max()<5]; C=[t for t in L if t.g.max()>=5]
print('losers never green, small, +5 %:',len(A),len(B),len(C),'| lost lakh',[round(sum(t.net for t in x)/1e5,2) for x in (A,B,C)])
for nm,X in (('losers',L),('winners',Wn)):
    P=[sp(t) for t in X]; P=[p for p in P if p is not None]
    print(nm,len(P),'Nifty against at the sale',sum(p[-1]<0 for p in P),'| never 5 points the right way',sum(p.max()<5 for p in P))
# whole quantity at +5 % : still there two seconds later?
def fullat(t,j): return t.full[j]
n=q2=p2=0; secs=[]
for t in C:
    ok=np.flatnonzero((t.g>=5)&t.full)
    if not len(ok): continue
    n+=1; s0=t.sec[t.k[ok[0]]]; secs.append(len(ok))
    j=np.flatnonzero(t.sec==s0+2)[0]                                   # the quote two seconds later, live quote or the last known one
    b,bq=t.bid[j],t.bq[j]; held=t.sec[j]<t.i1
    q2+=bool(held and 100*(b/t.paid-1)>=5 and bq>=t.q); p2+=bool(held and 100*(b/t.paid-1)>=5)
print('+5 % for the whole quantity',n,'| two seconds later: whole quantity',q2,', price alone',p2,'| seconds in all, middle',st.median(secs))
print('seconds in profit: small',st.median([(t.m>0).sum() for t in B]),', ten or less',sum((t.m>0).sum()<=10 for t in B),'| big',st.median([(t.m>0).sum() for t in C]))
R=[t for t in U if t.g.max()>=5]; print('reached +5 %',len(R),'won',sum(t.net>0 for t in R),round(sum(t.net for t in R if t.net>0)/1e5,2),'lost',sum(t.net<=0 for t in R),round(sum(t.net for t in R if t.net<=0)/1e5,2))
for nm,share in (('half',.5),('all',0.)):
    Y=[]
    for t in R:
        top=np.maximum.accumulate(t.g); k=np.flatnonzero((top>=5)&(t.g<=share*top))
        if len(k): Y.append((t.day,t.net-t.m[k[0]],t.net>0))
    a,b,nd=days([y[:2] for y in Y]); print(nm,'gone:',len(Y),'trades,',sum(y[2] for y in Y),'won; real sale less a sale at that mark',round(sum(y[1] for y in Y)),'range',a.round(),nd,'days')
# the day
D={}
for t in sorted(T,key=lambda t:t.to): D.setdefault(t.day,[]).append(t.net)
print('days',len(D)); pos=low=zero=0; dec=[0,0]; F=[]; rnd=np.random.default_rng(26); real=0; sim=np.zeros(4000); simz=np.zeros(4000)
for d,v in D.items():
    v=np.array(v); c=np.cumsum(v); top=max(0,c.max())
    if top>0:
        pos+=1; low+=c[-1]<top-1e-6; z=c[-1]<=0; zero+=z; real+=top-c[-1]
        if d>='2026-12-01': dec[1]+=1; dec[0]+=z
    F.append((round(top-c[-1],2),d,round(top,2),round(c[-1],2)))
    for i in range(4000):
        x=np.cumsum(rnd.permutation(v)); m=max(0,x.max())
        if m>0: sim[i]+=m-x[-1]; simz[i]+=x[-1]<=0
print('above zero',pos,'ended lower',low,'at or below zero',zero,'December',dec,'| given back in all',round(real),'random order',round(sim.mean()),np.percentile(sim,[2.5,97.5]).round(),'at or below zero',simz.mean().round(1))
for x in sorted(F,reverse=True)[:7]: print('  fall',x)
