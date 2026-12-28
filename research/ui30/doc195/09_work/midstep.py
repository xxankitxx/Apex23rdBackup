# Direct proof of the mid-step quote, from recorded rows only (no search): every row with a breakdown and not paused, a futures packet
# landing within x ms AFTER the publication's clock reading, while the packet before it was fresh (quote and trade 0 to 5 s old).
# Does the evidence show a futures price or not?
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from collections import defaultdict
from rebuild import load,T
from rebuild2 import Series
edges=[(0,.0005),(.0005,.001),(.001,.002),(.002,.003),(.003,.005),(.005,.01),(.01,.05),(.05,.2)]
tot=defaultdict(lambda:[0,0]); far=[0,0]; ex=[]
for dd in ('23','24'):
    day,op,E,P=load(dd); F=Series(P,1,6,2)
    for r in E:
        if r[13] is None or r[8]: continue
        t=r[1]; j=F.at(t)
        if j<0: continue
        qa=t-F.recv[j]; ta=t-F.ltt[j]
        if not(0<=qa<=4.9 and 0.02<=ta<=4.9 and F.ltt[j]>=op): continue      # clear of every other reason for a missing price
        has=r[13].get('fut') is not None
        z=j+1; d=F.t[z]-t if z<len(F.t) else 9
        for a,b in edges:
            if a<d<=b: tot[(a,b)][0 if has else 1]+=1; break
        else: far[0 if has else 1]+=1
        if not has: ex.append((day[-2:],T(t),round(1000*d,2),round(qa,2),round(ta,2)))
print('packet landed after the clock reading | rows with a price | rows without one')
for e in edges: print(f'  {1000*e[0]:6.1f} to {1000*e[1]:6.1f} ms   {tot[e][0]:6d} {tot[e][1]:6d}')
print('  later or none        ',far); print('rows without a price although quote and trade were fresh:',ex)
