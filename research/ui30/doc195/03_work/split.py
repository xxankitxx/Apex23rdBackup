from record import *
def line(nm,f):
    o=[]
    for h in(30,60,120):
        g=defaultdict(list)
        for t in L:
            if ok(t) and f(t):
                v=at(t,h)
                if v is not None: g[cell(100*v/t.cost)].append(t.net>0)
        o.append(f"{h}s "+' '.join(f"{c} {sum(g[c])}/{len(g[c])}" for c in('0-2','2-5','>5','not red')))
    x=[t for t in L if ok(t) and f(t)]; print(f"{nm:42s} n {len(x)} won {sum(t.net>0 for t in x)} | "+' | '.join(o))
line('Opening range to 1 Dec (stop 20 %)',lambda t:t.book=='spot_orb45' and t.day<='2026-12-01')
line('Opening range from 2 Dec (stop 10 %)',lambda t:t.book=='spot_orb45' and t.day>'2026-12-01')
line('Pullback to 27 Nov',lambda t:t.book=='apex_edge' and t.day<'2026-11-28')
line('Pullback from 28 Nov',lambda t:t.book=='apex_edge' and t.day>='2026-11-28')
line('both from 2 Dec',lambda t:t.day>'2026-12-01')
worst={b:sorted(round(100*(t.sold/t.paid-1),1) for t in L if t.book==b and (t.day>'2026-12-01')==late) [:4] for b in('apex_edge','spot_orb45') for late in(True,)}; print('worst rule results from 2 Dec',worst,'| Opening range before',sorted(round(100*(t.sold/t.paid-1),1) for t in L if t.book=='spot_orb45' and t.day<='2026-12-01')[:6])
import re
from collections import Counter
print(Counter((t.book,re.sub(r'[\d.:+%-]+','#',t.m['reason'])[:40]) for t in L).most_common(14))
# how many are red at all, and how the first minute's red compares with the cost of buying
for h in(30,60,120):
    v=[100*at(t,h)/t.cost for t in L if ok(t) and at(t,h) is not None]; print(h,'red',sum(x<0 for x in v),'of',len(v),'median',round(np.median(v),2))
f=[100*t.mark[0]/t.cost for t in L if ok(t) and len(t.mark)]; print('first mark red',sum(x<0 for x in f),'of',len(f),'median',round(np.median(f),2),'won when red',sum(t.net>0 for t in L if ok(t) and t.mark[0]<0),'won when not',sum(t.net>0 for t in L if ok(t) and t.mark[0]>=0))
c=[100*(t.buyfee+leg(t.bid[t.j[0]],t.q,t.day,False))/t.cost for t in L if ok(t)]; s=[100*(t.ask[t.j[0]]-t.bid[t.j[0]])/t.paid for t in L if ok(t)]; print('charges % median',round(np.median(c),2),'whole spread % median',round(np.median(s),2))
