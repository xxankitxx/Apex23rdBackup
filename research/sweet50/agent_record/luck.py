import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50")
import bench as B, random, numpy as np
def mk(seed,p):
    def f():
        R=random.Random(seed)
        def q(s):
            for b in("apex_edge","spot_orb45"):
                for k,x in enumerate(s.sigs):
                    if x.book==b and R.random()>p: return k,"own"
        return q
    return f
# keep only seconds with a pair signal, for speed
P=B.load()
for d in P["days"]:
    D=P["data"][d]; D["groups"]=[g for g in D["groups"] if any(r[1] in("apex_edge","spot_orb45") for r in g[1])]
for p in(.12,.2,.3,.45):
    S=[B.stat(B.run(mk(i,p))) for i in range(200)]; v=np.array([x["score"] for x in S])
    print(p,"trades",np.mean([x["n"] for x in S]),"score mean %.2f p90 %.2f p95 %.2f p99 %.2f"%(v.mean(),*np.percentile(v,[90,95,99])),"share>=2.78 %.3f >=2.98 %.3f >=3.2 %.3f"%tuple(np.mean(v>=t) for t in(2.78,2.98,3.2)))
