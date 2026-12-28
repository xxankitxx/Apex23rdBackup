"""Agent 26 on agent 20: the 80 trades and the frozen levels, two of its six questions on the pair, the same question on two years with printed minute closes only."""
from c import *
import statistics as st,collections
T=load(); A=[t for t in T if t.acct]; U=[t for t in A if t.scr]
def sup(t):
    s=t.r.get('sr_in') or {}; x=s.get('sup') or []; return float(x[0][0] if isinstance(x[0],(list,tuple)) else x[0]['level'] if isinstance(x[0],dict) else x[0]) if x else None
def res(t):
    s=t.r.get('sr_in') or {}; x=s.get('res') or []; return float(x[0][0] if isinstance(x[0],(list,tuple)) else x[0]['level'] if isinstance(x[0],dict) else x[0]) if x else None
R=[]
for t in U:
    m=mark(t,60,True)
    if m is not None and m<0: R.append((t,m))
print('red at one minute, whole quantity',len(R)); G=collections.defaultdict(list)
for t,m in R:
    s=sup(t); j=t.k[t.at[t.k]<=60]; g='no level' if s is None else 'broken' if (t.ask[j]<s-1e-6).any() else 'not broken'; G[g].append((t,m))
for g,v in G.items():
    d=[(t.day,t.net-m) for t,m in v]; r,_,n=days(d); print(' ',g,len(v),'days',n,'lost',sum(t.net<=0 for t,_ in v),'won',sum(t.net>0 for t,_ in v),'mark to sale',round(sum(x[1] for x in d)),r.round(),'two largest',round(sum(sorted([x[1] for x in d])[-2:])),'middle',round(st.median([x[1] for x in d])))
b=[1.*(t.net>0) for t,_ in G['broken']]; n=[1.*(t.net>0) for t,_ in G['not broken']]; D=sorted({t.day for g in ('broken','not broken') for t,_ in G[g]}); rng=np.random.default_rng(3); q=[]
C={g:{d:[(t.net>0) for t,_ in G[g] if t.day==d] for d in D} for g in ('broken','not broken')}
for r in rng.integers(0,len(D),(8000,len(D))):
    x=[v for k in r for v in C['broken'][D[k]]]; y=[v for k in r for v in C['not broken'][D[k]]]
    if x and y: q.append(np.mean(x)-np.mean(y))
print('  winners',round(100*np.mean(b)),'against',round(100*np.mean(n)),'difference',round(100*(np.mean(b)-np.mean(n))),np.round(100*np.percentile(q,[2.5,97.5])))
for d,h in (('2026-12-08','10:09:01'),('2026-12-15','09:47:06'),('2026-12-21','10:09:48')):
    t=[t for t in A if t.day==d and t.r['time_in']==h][0]; s,z=sup(t),res(t); i=t.k[t.ask[t.k]<s-1e-6]; j=t.k[t.bid[t.k]>z+1e-6]
    print(' ',d,h,t.r['key'][-8:],'paid',t.paid,'levels',s,z,'under at',round(t.at[i[0]],1) if len(i) else None,'over at',round(t.at[j[0]],1) if len(j) else None,'mark at 60 s, whole quantity',mark(t,60,True),'any size',mark(t,60,False),'best whole',round(max(t.m[t.full],default=0)),'result',round(t.net),'| units at the best bid 57-60 s',t.bq[t.k][(t.mt>57)&(t.mt<=60)],'needed',t.q,'usable',t.scr)
# the pair: question 1 (room under 2.5 %), question 4 (support lost for a minute)
P=[t for t in T if t.pair]
def after(t): r=t.r; a=r.get('entry_ask') or r['entry']; b=r.get('exit_bid') or r['exit']; return 100*((b-a)*t.q-fee(a*t.q,t.q,True,t.day)-fee(b*t.q,t.q,False,t.day))/(a*t.q)
def strat(rows,B=20000):                                               # rows: day, book, yes, value ; inside each book, weights n1*n2/(n1+n2)
    D=sorted({r[0] for r in rows}); bk=sorted({r[1] for r in rows}); S=np.zeros((len(D),len(bk),2,2))
    for d,b,y,v in rows: S[D.index(d),bk.index(b),int(y)]+=(v,1)
    def est(Z): m=Z[...,0]/np.maximum(Z[...,1],1e-9); n1,n0=Z[...,1,1],Z[...,0,1]; w=n1*n0/np.maximum(n1+n0,1e-9); return ((m[...,1]-m[...,0])*w).sum(-1)/np.maximum(w.sum(-1),1e-9)
    r=np.random.default_rng(1).integers(0,len(D),(B,len(D))); return round(float(est(S.sum(0))),2),np.percentile(est(S[r].sum(1)),[2.5,97.5]).round(2)
K=[t for t in P if t.r.get('sr_in')]; ro=[(t.day,t.book,(res(t) is not None and 100*(res(t)/t.paid-1)<2.5),after(t)) for t in K]
y=[r for r in ro if r[2]]; n=[r for r in ro if not r[2]]; print('pair with levels',len(K),'| Q1 room under 2.5 %: yes',len(y),round(np.mean([r[3] for r in y]),1),'no',len(n),round(np.mean([r[3] for r in n]),1),'difference',strat(ro))
H=[];lost=0
for t in K:
    s=sup(t); g=t.good.copy(); idx=np.flatnonzero(g&(t.sec>t.i0)&(t.sec<t.i1)) if s else []
    st0=None; ev=None
    for i in idx:
        if t.ask[i]<s-1e-6 and st0 is None: st0=t.at[i]
        elif st0 is not None and t.bid[i]>=s-1e-6:
            if t.at[i]-st0>=60: ev=st0+60; break
            st0=None
        if st0 is not None and t.at[i]-st0>=60: ev=st0+60; break
    if ev is None: continue
    j=[i for i in idx if t.at[i]>=ev+1]
    if not j: continue
    b=t.bid[j[0]]; e=(t.r.get('exit_bid') or t.sold); H.append((t.day,100*(e-b)/t.paid)); lost+=after(t)<=0
r,m,n=days(H); print('Q4 support lost for 60 s and still held:',len(H),'trades on',n,'days, lost',lost,'| what holding on added, % a trade',round(np.mean([h[1] for h in H]),2),m.round(2))
