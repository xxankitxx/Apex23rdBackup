from record import rng_,cell
import csv,numpy as np,sys,json
sys.path.insert(0,'D:/ApexOptions')
from apex.engine import summit_odds as SO
own=SO.load_pair(); tbl=SO.load()
R=list(csv.DictReader(open('hist_marks.csv')))
def g(b): return [r for r in R if b in(None,r['book'])]
for b in(None,'apex_edge','spot_orb45'):
    x=g(b); w=[(r['day'],100.*(float(r['net'])>0)) for r in x]; q=rng_(w); print('ALL' if b is None else b,'trades',len(x),'lost',sum(float(r['net'])<=0 for r in x),'won %.1f %% (%.0f-%.0f)'%(np.mean([v for _,v in w]),*q[:2]),'average %+.2f'%np.mean([float(r['net']) for r in x]))
    for h in(30,60,120):
        y=[r for r in x if r[f'v{h}']!='']; cells={}
        for r in y: cells.setdefault(cell(float(r[f'v{h}'])),[]).append(r)
        cells['red']=[r for c in('0-2','2-5','>5') for r in cells.get(c,[])]
        for c in('0-2','2-5','>5','red','not red'):
            z=cells.get(c,[])
            if not z: continue
            w=[(r['day'],100.*(float(r['net'])>0)) for r in z]; q=rng_(w); a=rng_([(r['day'],float(r['net'])) for r in z])
            pg=''
            if h>=60:
                P=[]
                for r in z:
                    gain=float(r[f'v{h}'])+.30      # the page's gain is bid against the ask paid, before fees: about 0.30 % of fees are in v
                    p=round(100*SO.predict(tbl['weights'],r['book'],h,gain,bool(int(r['zero']))),1); P.append(own['bands'][min(4,int(p/20))]['happened'])
                pg=f'| page would say {np.mean(P):.1f}'
            print(f"  {h:3d}s {c:8s} lost {sum(float(r['net'])<=0 for r in z):4d} won {sum(float(r['net'])>0 for r in z):4d} of {len(z):4d} days {q[4]:3d} won {np.mean([v for _,v in w]):5.1f} % ({q[0]:.0f}-{q[1]:.0f}) average {np.mean([float(r['net']) for r in z]):+.2f} ({a[0]:+.1f} to {a[1]:+.1f}) stood {np.mean([float(r[f'v{h}']) for r in z]):+.1f} {pg}")
