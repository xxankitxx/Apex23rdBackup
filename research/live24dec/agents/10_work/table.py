"""tables. change = the rule's mean minus the plain book's mean, per trade, days resampled 5000 times, 99 % range."""
import json,sys,numpy as np
rng=np.random.default_rng(10); f,cost=sys.argv[1],float(sys.argv[2]); R=[json.loads(l) for l in open(f)]
def B0(r,n): return r["jret"]-.51 if n<3 and "jret" in r else r["ret"]-cost   # live ideas 1, 2: the journal result
def variant(r,n):
    b=B0(r,n)
    if n==1: return None if r["paid"] is None else ([] if r["paid"] else [b])
    if n==2: return [] if r["open5"] else [b]
    if n==3: return None if r["exp"] else ([] if r["deep"] is None else [r["deep"]-cost])
    if n==4: return None if r["exp"] else [r["spent"]-cost]
    if n==5: return [b]+([] if r["again"] is None else [r["again"]-cost])
NM={1:"paid up",2:"opening move",3:"deeper",4:"spent",5:"reclaim"}
def boot(b,v,days):
    D=sorted(set(days)); ix={d:i for i,d in enumerate(D)}; X=np.zeros((len(D),4))
    for x,y,d in zip(b,v,days): X[ix[d]]+= [x,1,sum(y),len(y)]
    z=X[rng.integers(0,len(D),(5000,len(D)))].sum(1); g=z[:,2]/np.maximum(z[:,3],1)-z[:,0]/z[:,1]; return np.percentile(g,[.5,99.5]),np.percentile(g,[2.5,97.5])
def line(S,n):
    q=[(B0(r,n),variant(r,n),r["day"]) for r in S]; q=[x for x in q if x[1] is not None]
    b,v,d=zip(*q); fl=[x for y in v for x in y]; w,w5=boot(b,v,d); L=lambda a:sum(x<=0 for x in a)
    lc=sum(x<=0 and not any(y_<=0 for y_ in y) for x,y in zip(b,v)); wl=sum(x>0 and not any(y_>0 for y_ in y) for x,y in zip(b,v))
    nl=sum(max(0,sum(y_<=0 for y_ in y)-(x<=0)) for x,y in zip(b,v))
    return f"plain {len(b)} tr, {L(b)} lost, {np.mean(b):+.2f} | rule {len(fl)} tr, {L(fl)} lost, {np.mean(fl):+.2f} | change {np.mean(fl)-np.mean(b):+.2f} (99 % {w[0]:+.2f} to {w[1]:+.2f}; 95 % {w5[0]:+.2f} to {w5[1]:+.2f}) | losers gone {lc}, winners gone {wl}, new losers {nl} | sum {sum(b):+.0f} -> {sum(fl):+.0f}"
A=[r for r in R if r["kind"]=="real"]; B=[r for r in R if r["kind"]=="rand"]; D=sorted({r["day"] for r in A}); mid=D[len(D)//2]
print("days",len(D),D[0],D[-1],"second half from",mid,"| real",len(A),"random",len(B),"mean",round(np.mean([r["ret"]-cost for r in A]),2),round(np.mean([r["ret"]-cost for r in B]),2))
for n in range(1,6):
    print(f"\n{n} {NM[n]}"); print("  all     ",line(A,n)); print("  1st half",line([r for r in A if r["day"]<mid],n)); print("  2nd half",line([r for r in A if r["day"]>=mid],n)); print("  random  ",line(B,n))
    if n==5:
        for nm,S in(("real",A),("random",B)):
            x=[r["again"]-cost for r in S if r["again"] is not None]; print("   second buys",nm,len(x),"lost",sum(y<=0 for y in x),"mean %+.2f"%np.mean(x))
print("\nlosers' best price before the sale: ", {k:sum(r["best"]>=k for r in A if r["ret"]-cost<=0) for k in(5,8,10,15)},"of",sum(r["ret"]-cost<=0 for r in A),"| all that touched +10:",sum(r["best"]>=10 for r in A))
