import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50"); import bench as b, numpy as np, collections as c
# per phase, which books are good in BOTH halves (n>=8)
P=b.load(); Q=c.defaultdict(list); B=[0,15,30,45,75,105,150,195,240,285,330,362]
for i,d in enumerate(P["days"]):
    for r in P["data"][d]["rows"]:
        m=r[0]/60
        for lo,hi in zip(B,B[1:]):
            if lo<=m<hi: Q[(lo,r[1])].append((i,r[3]))
for lo in B[:-1]:
    Z=[]
    for (l,k),v in Q.items():
        if l!=lo or len({q[0] for q in v})<8: continue
        a=np.array([q[1] for q in v]); h=np.array([q[0]<15 for q in v])
        if h.sum()<3 or (~h).sum()<3: continue
        for e in (0,4,13):
            Z.append((min(a[h,e].mean(),a[~h,e].mean()),k,b.EXITS[e],len(a),a[h,e].mean(),a[~h,e].mean(),100*(a[:,e]>0).mean()))
    print(lo); [print("   %-20s %-9s n%d %+.1f %+.1f won%.0f"%z[1:]) for z in sorted(Z,reverse=True)[:9]]
