from mech import *
from lab import ev
from collections import Counter
I=[]
def T_(n,f,b=PAIR,ex="own",g=False): I.append((n,P(f,b,ex,g)))
yes=lambda s,c,x:True
def mp(d,default=()): return lambda s,c:d.get(c.h[-1]["reg"],default)
base={"WARMING":(A,E),"UNCERTAIN":(A,T,E),"COMPRESSION":(A,O,Q),"DIRECTIONAL":(A,O),"RANGE":(),"EXHAUSTION":(),"BREAKOUT":(O,E)}
def w(**k): z=dict(base); z.update(k); return z
T_("map +Leader in RANGE",yes,mp(w(RANGE=(L,)))); T_("map UNC pair",yes,mp(w(UNCERTAIN=PAIR))); T_("map WARM pair",yes,mp(w(WARMING=PAIR)))
T_("map COMP pair",yes,mp(w(COMPRESSION=PAIR))); T_("map pair+E in unc/warm",yes,mp(w(UNCERTAIN=(A,O,E),COMPRESSION=PAIR,BREAKOUT=PAIR))); T_("map UNC E",yes,mp(w(UNCERTAIN=(A,O,E))))
T_("map comp L",yes,mp(w(COMPRESSION=(A,O,L)))); 
def maj(m,d):
    def f(s,c):
        r=c.last("reg",s.t,m); return d.get(Counter(r).most_common(1)[0][0],())
    return f
for m in (5,15): T_(f"majority regime {m}m pair not RE",yes,maj(m,{k:PAIR for k in ("WARMING","UNCERTAIN","COMPRESSION","DIRECTIONAL","BREAKOUT")})); T_(f"majority {m} map",yes,maj(m,base))
def share(m,q,bad=("RANGE","EXHAUSTION")):
    def f(s,c,x):
        r=c.last("reg",s.t,m); return sum(z in bad for z in r)<=q*len(r)
    return f
for q in (.25,.4): T_(f"RE share 15m<={q}",share(15,q)); T_(f"RE share 15<={q} PAL",share(15,q),PAL)
# exits by state
T_("exit: range sell+10 else own",lambda s,c,x:"sell +10, stop -10" if x.f["regime"] in("RANGE","EXHAUSTION") else "own")
T_("exit: range sell+5",lambda s,c,x:"sell +5" if x.f["regime"] in("RANGE","EXHAUSTION") else "own")
T_("exit: rv<9.5 sell+8",lambda s,c,x:"sell +8" if (x.f["rv15_spot"] or 0)<9.5 else "own")
T_("exit: damp sell +10",lambda s,c,x:"sell +10" if x.f["gex_regime"]=="DAMPEN" else "own")
T_("exit stretched rng>1.2 sell+10",lambda s,c,x:"sell +10" if (x.f["range_vs_norm"] or 0)>1.2 else "own")
T_("exit stretched PAL",lambda s,c,x:"sell +10" if (x.f["range_vs_norm"] or 0)>1.2 else "own",PAL)
T_("exit against vwap +5",lambda s,c,x:"own" if x.f["vwap_side_with"] else "sell +5")
T_("exit against vwap +5 PAL",lambda s,c,x:"own" if x.f["vwap_side_with"] else "sell +5",PAL)
# votes
def votes(x):
    f=x.f; return sum([f["regime"] not in("RANGE","EXHAUSTION"),bool(f["vwap_side_with"]),(f["rv15_spot"] or 10)>=9,(f["range_vs_norm"] or 1)<=1.4,(f["spread_pct"] or .2)>=.18,(f["er60"] or .1)<=.2])
for k in (3,4,5): T_(f"votes>={k}",lambda s,c,x,k=k:votes(x)>=k); T_(f"votes>={k} PAL",lambda s,c,x,k=k:votes(x)>=k,PAL); T_(f"votes>={k} ALL",lambda s,c,x,k=k:votes(x)>=k,ALL)
# online learning
def dist(f,g):
    d=0
    for k,w_ in (("rv15_spot",3),("breadth_dir",.3),("er60",.1),("range_vs_norm",.4),("mv300",20),("vix",1)):
        if f.get(k) is not None and g.get(k) is not None: d+=((f[k]-g[k])/w_)**2
        else: d+=1
    return d+2*(f["gex_regime"]!=g["gex_regime"])+2*(f["regime"]!=g["regime"])+2*(f["vwap_side_with"]!=g["vwap_side_with"])
GOOD=(A,O,L,E,Q,T,B)
def knn(k,thr,same):
    def f(s,c,x):
        z=[(dist(x.f,g),r) for b,g,r in c.know if (b==x.book if same else b in GOOD)]
        if len(z)<k: return True
        z.sort(key=lambda q:q[0]); r=[q[1] for q in z[:k]]; return sum(v>0 for v in r)/k>=thr
    return f
for k in (7,15): 
  for th in (.4,.5): T_(f"knn{k}>{th}",knn(k,th,False),PAIR,"own",True); T_(f"knn{k}>{th} PAL",knn(k,th,False),PAL,"own",True)
def table(n,keyf,thr=0,pr=3):
    def f(s,c,x):
        r=[v for b,g,v in c.know if b==x.book and keyf(g)==keyf(x.f)]
        return sum(r)/(len(r)+pr)>=thr if len(r)>=n else True
    return f
for nm,kf in (("regime",lambda f:f["regime"]),("vwap",lambda f:f["vwap_side_with"]),("gex",lambda f:f["gex_regime"]),("vwap+dir",lambda f:(f["vwap_side_with"],(f["rv15_spot"] or 0)>10))):
    T_(f"learn table {nm}",table(3,kf),PAIR,"own",True); T_(f"learn table {nm} ALL",table(3,kf),ALL,"own",True); T_(f"learn table {nm} PAL",table(3,kf),PAL,"own",True)
if __name__=="__main__": ev(I)
