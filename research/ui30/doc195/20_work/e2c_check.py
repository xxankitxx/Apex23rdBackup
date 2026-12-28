from core import *
from collections import Counter,defaultdict
bad=defaultdict(list); n=0
for r in T:
    d=r['d']
    for k,q in (('w_to_pdh','prev high'),('w_to_pdl','prev low'),('w_to_pdc','prev close'),('w_dist_hi' if d>0 else 'w_dist_lo','day extreme')):
        if r[k] is None: continue
        n+=1; mine=r['ahead'][q]*(d if q!='day extreme' else 1); df=abs(r[k]-mine)
        if df>8: bad[r['day'],q].append((round(r[k],1),round(mine,1)))
print('compared',n,'more than 8 points apart',sum(map(len,bad.values()))); [print(k,len(v),v[:3]) for k,v in sorted(bad.items())]
