import sys,collections,warnings; warnings.filterwarnings('ignore'); from fast import *; from core2 import *; import core,time; core.KEEP=True
al=sorted({r[1] for d in P['days'] for r in P['data'][d]['rows']}); al=[b for b in al if np.mean([any(r[1]==b for r in P['data'][d]['rows']) for d in P['days']])>.4]
N=[n for n in {'--none':1,'or_notagainst':1,'real':1,'strspike':1,**{k:1 for k in NEW},**F2,**CO} if n not in('knn','exitpath','exitvol','learned','todaystate')]
a,b=map(int,sys.argv[1].split('/')); r2=np.random.default_rng(5); QS=[set(r2.permutation(al)[:10]) for i in range(14)]; ac=collections.defaultdict(list); t0=time.time(); full=pre(None)
for q in QS:
    sub=[(d,[z for z in L if any(r[1] in q for r in z[1])]) for d,L in full]; q=sorted(q); PRE[frozenset(q)]=sub
    for n in N[a::b]:
        for st in (None,10):
            R=frun(pol2(q,ALL[n],'own',st),q); s=stat(R); tr=np.array([x.r for m in R.values() for x in m]+[0]); ac[n,st].append((s['score'],stat(R,H1)['score'],stat(R,H2)['score'],s['dlost'],tr.mean(),(tr>0).mean(),len(tr)))
    del PRE[frozenset(q)]
    if time.time()-t0>85: break
for n in N[a::b]:
    u,v=np.mean(ac[n,None],0),np.mean(ac[n,10],0); print(f"{v[0]:+5.2f} {n:20} stop10: h {v[1]:+.2f} {v[2]:+.2f} lostdays {v[3]:4.1f} avg {v[4]:+.2f} win {v[5]:.2f} | nostop {u[0]:+5.2f} h {u[1]:+.2f} {u[2]:+.2f} lost {u[3]:4.1f} avg {u[4]:+.2f} win {u[5]:.2f} n {u[6]:.0f} panels {len(ac[n,10])}",flush=True)
