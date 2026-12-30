import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50")
import bench, numpy as np, time
from bisect import bisect_right
P=bench.load(); H=P["days"][:15]; G=P["days"][15:]; CNT="D:/ApexOptions/research/sweet50/agent_market/count.txt"
class F:                                             # same view as the bench, worked out only when asked for
    def __init__(z,D,d,t,g,mine,cap,past): z.D=D; z.day=d; z.t=t; z.min=t//60; z.facts=D["facts"]; z.g=g; z.mine=list(mine); z.pnl=100*(cap-1); z.past=past
    @property
    def done(z): return z.D["fin"][:bisect_right(z.D["os"],z.t)]
    @property
    def recent(z): return z.D["ops"][bisect_right(z.D["is"],z.t-901):bisect_right(z.D["is"],z.t-1)]
SG={d:[(t,g,[bench.Sig(r[1],r[2],r[5]) for r in g]) for t,g in P["data"][d]["groups"] if t<=21600] for d in P["days"]}
def run(make):
    pol=make(); out={}; past=[]
    for d in P["days"]:
        D=P["data"][d]; free=-1; mine=[]; cap=1.0
        for t,g,sg in SG[d]:
            if t<=free: continue
            s=F(D,d,t,g,mine,cap,past); s.sigs=sg; a=pol(s)
            if a is None: continue
            k,e=a; r=g[k]; x=float(r[3][bench.EI[e]]); o=int(r[4][bench.EI[e]]); mine.append(bench.My(r[1],r[2],e,t,o,x)); cap*=1+x/100; free=o
        out[d]=mine; past=past+[(d,D["facts"],D["sum"])]
    return out
def ev(items,count=True):
    Z=[]
    for n,mk in items:
        r=run(mk); Z.append((bench.stat(r),n,bench.stat(r,H)["score"],bench.stat(r,G)["score"]))
    if count: open(CNT,"a").write(f"{len(items)}\n")
    for s,n,a,b in sorted(Z,key=lambda z:-z[0]["score"]): print(bench.line(n,s).replace(" | Rs lakh"," |"),f"| {a:+.2f} {b:+.2f}")
    return Z
