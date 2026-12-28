from core import *
from collections import defaultdict,Counter
L=load(lambda m:m['book'] in('apex_edge','spot_orb45')); print(len(L),Counter(t.book for t in L),'found in archive',sum(t.m['found'] for t in L))
print('days with a trade',{b:len({t.day for t in L if t.book==b}) for b in('apex_edge','spot_orb45')},'any',len({t.day for t in L}))
print('first/last',{b:(min(t.day for t in L if t.book==b),max(t.day for t in L if t.book==b)) for b in('apex_edge','spot_orb45')})
by=defaultdict(list)
for t in L: by[t.day,t.m['key']].append(t)
n=Counter()
for k,v in by.items():
    v.sort(key=lambda t:t.ti)
    for a,b in zip(v,v[1:]):
        g=b.ti-a.ti
        if g<=300: n[(a.book==b.book, '<=2s' if g<=2 else '<=60s' if g<=60 else '<=300s')]+=1; print(k,a.book,b.book,a.m['time_in'],b.m['time_in'],a.m['time_out'],b.m['time_out'],a.paid,b.paid,a.q,b.q)
print(n)
# overlapping positions of the two books on the same side
o=0
for a in L:
    for b in L:
        if a.day==b.day and a.book=='apex_edge' and b.book=='spot_orb45' and a.m['rr']==b.m['rr'] and a.ti<b.to and b.ti<a.to: o+=1
print('overlapping same side pairs of the two books',o)
print('recorded gap',sum(str(t.m['gap'])=='True' for t in L),'price check >1%',sum(not abs(t.near)<=1 for t in L),'true fill rows',sum(t.true for t in L),'clock',Counter(t.clock for t in L))
for h in(30,60,120): print(h,'open',sum(t.to-t.ti>=h for t in L),'fresh top quote',sum(at(t,h) is not None for t in L),'full',sum(at(t,h,True) is not None for t in L))
