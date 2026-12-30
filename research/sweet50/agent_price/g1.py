from fast import *; from core import *; import core; core.KEEP=True
PA=["apex_edge","spot_orb45"]; LS=PA+["c20_9s"]; W=PA+['c20_9s','edge_gate_trail','edge_bracket_only','m2.0_s0.5','sq_expand','ch_break','t28_st20','spot_pb45']
Z=[]
G=dict(GATES); G['--none']=lambda c:True
import sys
N=[k for k in G]
if len(sys.argv)>1: a,b=map(int,sys.argv[1].split('/')); N=N[a::b]
for n in N:
    g=G[n]
    r=[]
    for pn,q in (('pair',PA),('Ls',LS),('wide',W)):
        for e in ('own','sell +20'):
            for st in (None,5):
                R=frun(pol(q,g,e,st),q); s=stat(R); r.append((s['score'],stat(R,H1)['score'],stat(R,H2)['score'],s['quiet'],s['dlost'],s['n'],s['lost']))
    Z.append((np.mean([x[0] for x in r]),n,r))
print('avg | (pair own, pair own5, pair20, 20/5) (Ls..)(wide..)')
for a,n,r in sorted(Z,key=lambda z:-z[0]): print(f"{a:+5.2f} {n:12}"+' '.join(('| ' if i%4==0 else '')+f"{x[0]:+5.2f}" for i,x in enumerate(r))+f" || wide-own h {r[8][1]:+.2f} {r[8][2]:+.2f} q{r[8][3]} L{r[8][4]} {r[8][6]}/{r[8][5]}; w5 h {r[9][1]:+.2f} {r[9][2]:+.2f} q{r[9][3]} L{r[9][4]} {r[9][6]}/{r[9][5]}")
