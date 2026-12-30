from fast import *; from core2 import *; core.KEEP=True
PA=["apex_edge","spot_orb45"]; Z=[]
for n,f in F2.items():
    r=[]
    for q in (PA,W):
        for st in (None,5,15): R=frun(pol2(q,f,'own',st),q); s=stat(R); r.append(s); s['h']=(stat(R,H1)['score'],stat(R,H2)['score'])
    Z.append((sum(x['score'] for x in r)/6,n,r))
for a,n,r in sorted(Z,key=lambda z:-z[0]): print(f"{a:+.2f} {n:11}"+' '.join(f"{x['score']:+.2f}" for x in r)+f" | W5 h {r[4]['h'][0]:+.2f} {r[4]['h'][1]:+.2f} L{r[4]['dlost']} {r[4]['lost']}/{r[4]['n']} | W15 h {r[5]['h'][0]:+.2f} {r[5]['h'][1]:+.2f} L{r[5]['dlost']} {r[5]['lost']}/{r[5]['n']}")
