"""Agent 26: the first reading taken apart (agent 03); the hurdle in Nifty points (agent 20)."""
from c import *
import statistics as st
T=load(); U=[t for t in T if t.acct and t.scr]
def parts(X):
    a=[];b=[];c=[]
    for t in X:
        k=t.k[0]; md=(t.bid[k]+t.ask[k])/2; a.append(100*(t.fb+fee(t.bid[k]*t.q,t.q,False,t.day))/t.V); b.append(100*(t.ask[k]-t.bid[k])/2/t.paid); c.append(100*(md/t.paid-1))
    return [round(f(v),3) for v in (a,b,c) for f in (st.median,np.mean)]
red=[t for t in U if t.m[0]<0]; P=[t for t in T if t.pair and t.ok_ and abs(t.near)<=1 and len(t.k)]
for n,X in (('account usable',U),('of them red',red),('red, lost',[t for t in red if t.net<=0]),('red, won',[t for t in red if t.net>0]),('live pair',P),('live pair red',[t for t in P if t.m[0]<0])): print(n,len(X),'charges, half spread, middle price against paid (middle one, average)',parts(X))
Q=[t for t in T if t.pair and t.day>='2026-11-09' and t.r.get('delta_in') and t.r.get('entry_bid') and t.r.get('entry_ask')]; h=[];s=[];rs=[];pc=[]
for t in Q:
    a,b=t.r['entry_ask'],t.r['entry_bid']; d=abs(t.r['delta_in']); c=(a-b)*t.q+fee(a*t.q,t.q,True,t.day)+fee(b*t.q,t.q,False,t.day); h.append(c/t.q/d); s.append((a-b)/d); rs.append(c); pc.append(100*c/(a*t.q))
print('pair since 9 Nov',len(Q),'| in and out cost in Nifty points',round(st.median(h),2),', spread alone',round(st.median(s),2),'| rupees',round(st.median(rs)),'%',round(st.median(pc),2),'five to 95',np.percentile(pc,[5,95]).round(2))
