import sys; sys.path.insert(0,'D:/ApexOptions/research/sweet50')
import bench as B, numpy as np
P=B.load(); days=P["days"]; print(P.keys(), len(days))
D=P["data"][days[3]]; print(D["rows"][5], D["facts"], len(D["rows"]))
R=B.run(B.pair)
for d in days:
    m=R[d]; print(d,{k:(round(v,2) if isinstance(v,float) else v) for k,v in P["data"][d]["facts"].items()},len(P["data"][d]["rows"]),len(P["data"][d]["sum"]),[(x.book[:4],x.rr,x.i//60,(x.o-x.i)//60,round(x.r)) for x in m], round(100*(np.prod([1+x.r/100 for x in m])-1)))
bk={}
for i,d in enumerate(days):
    for r in P["data"][d]["rows"]: bk.setdefault(r[1],[]).append((i,r[3]))
Z=[]
for b,v in bk.items():
    a=np.array([x[1][0] for x in v]); h=np.array([x[0]<15 for x in v]); e=np.array([x[1] for x in v],float).mean(0)
    Z.append((a.mean(),b,len(a),(a>0).mean(),len({x[0] for x in v}),a[h].mean() if h.any() else 0,a[~h].mean() if (~h).any() else 0,B.EXITS[e.argmax()],e.max()))
for z in sorted(Z,reverse=True): print("%6.2f %-22s n%4d win%.2f days%3d halves %6.2f %6.2f best %s %.2f"%z)
