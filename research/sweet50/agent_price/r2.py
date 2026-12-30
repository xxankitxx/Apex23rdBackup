import sys; from fast import *; from core import *; import core, zlib; core.KEEP=True
al=sorted({r[1] for d in P['days'] for r in P['data'][d]['rows']})
al=[b for b in al if np.mean([any(r[1]==b for r in P['data'][d]['rows']) for d in P['days']])>.4]
G=dict(GATES); G['--none']=lambda c:True
for q_ in (70,50,30): G[f'--rnd{q_}']=(lambda q:lambda c: zlib.crc32(repr((round(c.p[0],2),c.n,c.g,q)).encode())%100<q)(q_)
a,b=map(int,sys.argv[1].split('/')); r2=np.random.default_rng(5); QS=[list(r2.permutation(al)[:10]) for i in range(16)]
import collections; ac=collections.defaultdict(list)
for i,q in enumerate(QS):
    pre(q)
    for n in list(G)[a::b]:
        for st in (None,5):
            R=frun(pol(q,G[n],'own',st),q); s=stat(R); tr=[x.r for m in R.values() for x in m]; ac[n,st].append((s['score'],stat(R,H1)['score'],stat(R,H2)['score'],s['dlost'],s['quiet'],np.mean(tr),np.mean(np.array(tr)>0),len(tr)))
    PRE.clear()
for n in list(G)[a::b]:
    u,v=np.mean(ac[n,None],0),np.mean(ac[n,5],0); print(f"{v[0]:+5.2f} {n:12} stop5: h {v[1]:+.2f} {v[2]:+.2f} lostdays {v[3]:4.1f} quiet {v[4]:3.1f} avg {v[5]:+.2f} win {v[6]:.2f} | nostop {u[0]:+5.2f} h {u[1]:+.2f} {u[2]:+.2f} lost {u[3]:4.1f} avg {u[5]:+.2f} win {u[6]:.2f} n {u[7]:.0f}")
