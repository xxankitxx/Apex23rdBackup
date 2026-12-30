import mech
from lab import *
from mech import *
import random
random.seed(1)
RG=["WARMING","UNCERTAIN","COMPRESSION","DIRECTIONAL","RANGE","EXHAUSTION","BREAKOUT"]
PO=[(),(A,O),(A,O,L),(A,E),(A,T,E),(A,O,Q),(O,E),(L,)]
v=[];hs=[]
for i in range(110):
    d={r:random.choice(PO) for r in RG}; r=run(P(lambda s,c,x:True,lambda s,c:d[c.h[-1]["reg"]])); v.append(bench.stat(r)["score"]); hs.append((bench.stat(r,H)["score"],bench.stat(r,G)["score"]))
v=np.array(v); print("random regime maps", np.round(np.percentile(v,[5,25,50,75,95,99,100]),2)); print("half1-half2 correlation",np.corrcoef(np.array(hs).T)[0,1])
# random refusal of the same number of pair trades
w=[]
for i in range(110):
    q=random.Random(i); r=run(P(lambda s,c,x:q.random()>.2)); w.append(bench.stat(r)["score"])
print("pair, 20% refused at random", np.round(np.percentile(w,[5,50,95,99,100]),2))
n=m=0
for d in bench.load()["days"]:
    for t,g,sg in SG[d]:
        z={x.f["regime"] for x in sg if x.f.get("regime")}
        if len(sg)>1: n+=1; m+=len(z)>1
print("same-second regime disagreements",m,"of",n)
b=[]
for d in bench.load()["days"][:4]:
    b.append([(t//60,sg[0].f["regime"],sg[0].book) for t,g,sg in SG[d]][100:140])
print(b[0]); 
