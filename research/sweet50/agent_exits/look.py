import sys; sys.path.insert(0,'..'); import bench as B, numpy as np
P=B.load(); H=P["days"][:15]; Z=P["days"][15:]
def fx(books,e):
    def mk():
        def p(s):
            for b in books:
                for k,x in enumerate(s.sigs):
                    if x.book==b: return k,e
        return p
    return mk
from collections import Counter
sets={'pair':("apex_edge","spot_orb45"),'edge':("apex_edge",),'orb':("spot_orb45",)}
for n,bs in sets.items():
    print(n)
    for e in B.EXITS:
        r=B.run(fx(bs,e)); print(B.line(e,B.stat(r)), "%+.2f %+.2f"%(B.stat(r,H)['score'],B.stat(r,Z)['score']))
print([(d,P['data'][d]['facts']) for d in P['days']])
c=Counter(r[1] for d in P['days'] for r in P['data'][d]['rows']); print(c)
D=P['data'][P['days'][5]]; print(D['rows'][3])
