"""Same trades, but the market readings come from another day at the same time of day: how high does the best of the fifty go by luck?"""
import sys, random, lab, mech, bench
from bisect import bisect_left
seed=int(sys.argv[1]); rnd=random.Random(seed); D=bench.load()["days"]; o=D[:]; 
while any(a==b for a,b in zip(D,o)): rnd.shuffle(o)
new={}
for d,e in zip(D,o):
    src=[(t,x) for t,g,sg in lab.SG[e] for x in sg]; by={}
    for t,x in src: by.setdefault(x.book,[]).append((t,x.f))
    allt=[t for t,x in src]; Z=[]
    for t,g,sg in lab.SG[d]:
        q=[]
        for x in sg:
            v=by.get(x.book) or [(t2,x2.f) for t2,x2 in src]; f=min(v,key=lambda z:abs(z[0]-t))[1] if len(v)<400 else src[min(bisect_left(allt,t),len(src)-1)][1].f
            q.append(bench.Sig(x.book,x.rr,f))
        Z.append((t,g,q))
    new[d]=Z
lab.SG.clear(); lab.SG.update(new)
S=[(bench.stat(lab.run(m["make"]))["score"],m["name"]) for m in mech.MECHS]; S.sort(reverse=True)
print(seed,"best",[(round(a,2),n[:30]) for a,n in S[:3]],"median",round(S[25][0],2),"C1",[round(a,2) for a,n in S if n.startswith("C1")],flush=True)
