"""Agent 03. Did the two live books keep one stop through the record? Results beyond -12 % of the price paid, by book and month (as recorded)."""
from record import *
import collections
g=collections.defaultdict(list)
for t in L: g[t.book,t.day[:7]].append((round(float(100*t.net/t.cost),1),t.day,t.m['time_in']))
for k in sorted(g): print(k,'trades',len(g[k]),'beyond -12 %:',[x for x in sorted(g[k]) if x[0]<-12][:12])
for h in(30,60,120):
    r=[t for t in L if ok(t) and at(t,h) is not None and at(t,h)<0]
    print(h,'red',len(r),'lost',sum(t.net<=0 for t in r),'won',sum(t.net>0 for t in r),'by book',{b:(sum(t.net<=0 for t in r if t.book==b),sum(t.net>0 for t in r if t.book==b)) for b in('apex_edge','spot_orb45')})
