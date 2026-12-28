from c import *
T=load(); A=[t for t in T if t.acct]; P=[t for t in T if t.pair]
def row(X):
    S=[t for t in X if t.scr]; L=[t for t in S if t.net<=0]; return len(X),'screened',len(S),'won/lost',len(S)-len(L),len(L),'never green',sum(t.m.max()<=0 for t in L),'losses after +5 %',sum(t.g.max()>=5 for t in L)
print('Pullback',row([t for t in P if t.book=='apex_edge'])); print('Opening range',row([t for t in P if t.book=='spot_orb45'])); print('Conductor',row([t for t in A if t.book=='conductor']))
L=[t for t in A if t.net<=0 and len(t.m)]; print('all 334: losers',sum(t.net<=0 for t in A),'never green, small, +5 %',sum(t.m.max()<=0 for t in L),sum(t.m.max()>0 and t.g.max()<5 for t in L),sum(t.g.max()>=5 for t in L),'no path',sum(t.net<=0 and not len(t.m) for t in A))
U=[t for t in A if t.scr]; R=[t for t in U if (mark(t,60,True) or 0)<0]; pr=[t for t in R if t.r.get('src') in('apex_edge','spot_orb45')]
def sup(t): x=(t.r.get('sr_in') or {}).get('sup') or []; return float(x[0][0] if isinstance(x[0],(list,tuple)) else x[0]['level'] if isinstance(x[0],dict) else x[0]) if x else None
b=[t for t in pr if sup(t) and (t.ask[t.k[t.at[t.k]<=60]]<sup(t)-1e-6).any()]; n=[t for t in pr if t not in b]
print('of the 80 the live pair\'s',len(pr),'broken',len(b),'lost',sum(t.net<=0 for t in b),'| not',len(n),'lost',sum(t.net<=0 for t in n),'without level',sum(sup(t) is None for t in pr))
for d,h in (('2026-12-08','10:09:01'),('2026-12-15','09:47:06'),('2026-12-21','10:09:48'),('2026-12-24','09:28:57')): print(d,h,[t.r.get('src') for t in A if t.day==d and t.r['time_in']==h])
o=[t for t in R if t not in pr]; print('others',len(o),'won',sum(t.net>0 for t in o),round(sum(t.net-mark(t,60,True) for t in o)))
# agent 04: which sale protects nothing below the line: the pair's trades sold with a gain by anything but target, level, lock or clock
import collections,re
print(collections.Counter((t.book,re.split(r'[ (]',str(t.r['reason']))[0]) for t in P if t.net>0))
