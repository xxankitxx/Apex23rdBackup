"""Distances (in widths) of the real levels, used only to place the made-up levels. No outcomes."""
from lib15 import *
D=[]; 
for day in DAYS[int(sys.argv[1])::3]:
    rs=rows(day)
    if not rs: continue
    d=Day(day)
    for key,t,book,row,px,sup,res in spaced(rs):
        o=d.opt(key)
        if o is None: continue
        s=start(o,int(math.floor(t))-d.base)
        if s is None or abs(s[0]/px-1)>.03: continue
        for sg,L in ((1,sup),(-1,res)):
            if L and sg*(s[0]-L[0][0])/s[1]>=1.5: D.append(sg*(s[0]-L[0][0])/s[1])
np.save(H+'pool.npy',np.array(D)); print(len(D),np.round(np.quantile(D,[.1,.5,.9]),2))
