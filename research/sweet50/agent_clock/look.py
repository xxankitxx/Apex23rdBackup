import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50"); import bench as b, numpy as np, collections as c
P=b.load()
R=b.run(b.pair)
for i,d in enumerate(P["days"]):
    D=P["data"][d]; f=D["facts"]; m=R[d]
    print(i,f, len(D["rows"]), "%+.0f"%(100*(np.prod([1+x.r/100 for x in m])-1)), [f"{x.book[0]}{x.i//60}:{x.r:+.0f}" for x in m])
T=[(i,r[1],r[0]//60,r[2],r[3],D["facts"]) for i,d in enumerate(P["days"]) for D in [P["data"][d]] for r in D["rows"]]
B=c.defaultdict(list)
for x in T: B[x[1]].append(x)
print(len(B)); 
Z=[]
for k,v in B.items():
    a=np.array([x[4][0] for x in v]); h=np.array([x[0]<15 for x in v]); dd=c.defaultdict(float)
    for x in v: dd[x[0]]+=x[4][0]
    Z.append((a.mean(),k,len(a),(a>0).mean()*100,a[h].mean() if h.any() else 0,a[~h].mean() if (~h).any() else 0,len(dd),sum(q>0 for q in dd.values())))
for z in sorted(Z,reverse=True): print("%+.2f %s n%d won%.0f halves %+.1f %+.1f days %d up %d"%z)
