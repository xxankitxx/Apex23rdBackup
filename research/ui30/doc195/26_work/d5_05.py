"""Agent 26 on agent 05: cheaper offers, a control of my own, break-even prices, the big profit figure."""
from c import *
import statistics as st
T=load(); A=[t for t in T if t.acct]; U=[t for t in A if t.scr]
def look(t,ref=None,H=60):
    """full-size offers in the seconds strictly inside the hold, ending within H seconds of the purchase"""
    j=t.k[(t.at[t.k]<=H)&(t.aq[t.k]>=t.q)]; return j
L=[t for t in U if t.net<=0]; Wn=[t for t in U if t.net>0]; R={}
for nm,X in (('losers',L),('winners',Wn)):
    n=ch=en=four=0; off=[]; need=[]; small=[]; big=[]; hold=[0,0,0]
    for t in X:
        j=look(t)
        if not len(j): continue
        n+=1; lo=t.ask[j].min(); d=t.paid-lo; c=lo<t.paid-.001; ch+=c; off.append(max(0,d)); nd=max(0,-t.net/t.q); need.append(nd); e=c and d>=nd-1e-9; en+=e
        if nm=='losers' and c:
            f=j[t.ask[j]<t.paid-.001][0]; b=t.k[t.k<f]; four+=len(b)>0 and (100*(t.bid[b]/t.paid-1)).max()>=5; (small if e else big).append(-t.net)
        if t.to-t.ti>=60 and len(j)>=10: hold[0]+=1; hold[1]+=c; hold[2]+=e
    print(nm,len(X),'full-size offer',n,'cheaper',ch,'enough',en,'| middle fall',round(st.median(off),3),'needed',round(st.median(need),3),'| 5 % up first',four,'| held a minute, ten offers',hold,('| losses erased, middle',round(st.median(small)),'others',round(st.median(big))) if small else '')
P=[t for t in T if t.pair]
for nm,X in (('losers',[t for t in P if t.net<=0]),('winners',[t for t in P if t.net>0])):
    n=ch=en=0; off=[]; need=[]
    for t in X:
        j=look(t)
        if not len(j): continue
        n+=1; d=t.paid-t.ask[j].min(); c=d>.001; ch+=c; nd=max(0,-t.net/t.q); en+=c and d>=nd-1e-9; off.append(max(0,d)); need.append(nd)
    print('pair',nm,len(X),'offer',n,'cheaper',ch,'never',n-ch,'enough',en,'middle fall',round(st.median(off),2),'needed',round(st.median(need),2))
# never cheaper against cheaper, per trade result in per cent of the price paid
for nm,X in (('account screened',U),('live pair, all',P)):
    G={0:[],1:[]}
    for t in X:
        j=look(t)
        if len(j): G[int(t.ask[j].min()<t.paid-.001)].append((t.day,100*t.net/t.V,t.net>0))
    for g in (0,1): print(nm,'cheaper' if g else 'never cheaper',len(G[g]),'won',sum(x[2] for x in G[g]),'average',round(np.mean([x[1] for x in G[g]]),2))
    D=sorted({x[0] for g in G.values() for x in g}); rng=np.random.default_rng(5); s=np.array([[sum(x[1] for x in G[g] if x[0]==d) for d in D] for g in (0,1)]); n=np.array([[sum(x[0]==d for x in G[g]) for d in D] for g in (0,1)]); r=rng.integers(0,len(D),(20000,len(D)))
    q=s[0][r].sum(1)/np.maximum(n[0][r].sum(1),1)-s[1][r].sum(1)/np.maximum(n[1][r].sum(1),1); print('   difference',round(np.mean([x[1] for x in G[0]])-np.mean([x[1] for x in G[1]]),2),np.percentile(q,[2.5,97.5]).round(2))
# control: every second of the ten minutes before the purchase, same option, same units, same length of look; both priced at the offer of the second
for nm,X in (('account',A),('live pair',P)):
    V=[]
    for t in X:
        if not t.ok_ or t.i0-t.r['s0']<120: continue
        H=int(min(60,t.to-t.ti))
        if H<2: continue
        z=t.i0-t.r['s0']; s=np.where(t.good&(t.aq>=t.q),t.ask,np.inf); m=len(s)
        lo=np.array([s[i+1:i+1+H].min() if i+1+H<=m else np.nan for i in range(m)]); ok=t.good&np.isfinite(lo); own=[i for i in (z,z-1,z+1) if ok[i]]
        if not own: continue
        pre=np.flatnonzero(ok[:z-60]); pre=pre[pre>=z-600]
        if len(pre)<30: continue
        V.append((t.day,float(lo[own[0]]<t.ask[own[0]]-.001)-float((lo[pre]<t.ask[pre]-.001).mean()),float(lo[own[0]]<t.ask[own[0]]-.001),float((lo[pre]<t.ask[pre]-.001).mean())))
    a,b,n=days([(v[0],100*v[1]) for v in V]); print('control',nm,len(V),'ours',round(100*np.mean([v[2] for v in V]),1),'other seconds before',round(100*np.mean([v[3] for v in V]),1),'difference',round(100*np.mean([v[1] for v in V]),1),b.round(1))
# the eight real trades
tot=green=wrong=hi=0; D=[]
for t in [t for t in A if t.tf]:
    q=t.q; fb=t.r.get('buy_fee') or t.fb; f0=fee(0,q,False,t.day); sh=(fee(1e6,q,False,t.day)-f0)/1e6; ev=(t.V+fb+f0)/(q*(1-sh)); last=t.last[t.k]; big=last*q-t.V-fb
    m=t.m; D+=list(big-m); tot+=len(m); hi+=(big>m+.5).sum(); g=last>=t.paid; green+=g.sum(); wrong+=(g&(m<=0)).sum()
    print(t.day,t.r['time_in'],'paid',round(t.paid,2),'even',round(ev,2),'above',round(100*(ev/t.paid-1),3),'% | bought',t.r.get('fill_in'),t.r.get('fill_in_why'),'| at the price paid it loses',round(fee(t.V,q,False,t.day)+fb),'| spread now, middle',round(st.median((t.ask[t.k]-t.bid[t.k])*q)))
print('held seconds',tot,'big figure above a sale at the best bid',round(100*hi/tot,1),'% middle',round(st.median(D)),'| green seconds',green,'of which a sale lost',wrong)
