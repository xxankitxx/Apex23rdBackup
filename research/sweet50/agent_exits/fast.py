"""Same result as bench.run for policies that only ever buy from a small book set (seconds with no such signal are skipped). Exploration only."""
import sys; sys.path.insert(0,'D:/ApexOptions/research/sweet50'); import bench as B, numpy as np
from bisect import bisect_right
P=B.load(); H=P["days"][:15]; Z=P["days"][15:]
def frun(make,books):
    pol=make(); out={}; past=[]
    for d in P["days"]:
        D=P["data"][d]; free=-1; mine=[]; cap=1.
        for t,g in D["groups"]:
            if t<=free or t>21600 or not any(r[1] in books for r in g): continue
            s=B.S(); s.day,s.t,s.min,s.facts=d,t,t//60,D["facts"]; s.sigs=[B.Sig(r[1],r[2],r[5]) for r in g]
            s.done=D["fin"][:bisect_right(D["os"],t)]; n=bisect_right(D["is"],t-1); a=bisect_right(D["is"],t-901); s.recent=D["ops"][a:n]
            s.live=[D["ops"][q] for q in range(n) if D["ends"][q]>t]; s.mine=mine; s.pnl=100*(cap-1); s.spot=D["spot"][:t//60]; s.straddle=D["straddle"][:t//60]; s.past=past
            a=pol(s)
            if a is None: continue
            k,e=a; r=g[k]; x=float(r[3][B.EI[e]]); o=int(r[4][B.EI[e]]); mine.append(B.My(r[1],r[2],e,t,o,x)); cap*=1+x/100; free=o
        out[d]=mine; past=past+[(d,D["facts"],D["sum"])]
    return out
def show(n,mk,books):
    r=frun(mk,books); a=B.stat(r); print(B.line(n,a),"| %+.2f %+.2f"%(B.stat(r,H)['score'],B.stat(r,Z)['score'])); return r
if __name__=="__main__":
    from collections import defaultdict
    N=defaultdict(int); W=defaultdict(list)
    for d in P["days"]:
        for r in P["data"][d]["rows"]: W[r[1]].append([float(x) for x in r[3]])
    for b in sorted(W,key=lambda b:-np.mean([x[0] for x in W[b]])):
        w=np.array(W[b]); m=w.mean(0); j=np.argsort(-m)[:3]
        if len(w)>=25: print(f"{b:14}{len(w):4} own {m[0]:+.2f} won {100*(w[:,0]>0).mean():.0f}  +10own {m[4]:+.2f} won {100*(w[:,4]>0).mean():.0f} s-10 {m[14]:+.2f} s5 {m[13]:+.2f} | "+" ".join(f"{B.EXITS[i]} {m[i]:+.2f}" for i in j))
