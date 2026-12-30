import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50")
import bench, numpy as np, collections as C
P=bench.load(); print(P.keys(), len(P["days"])); D=P["data"]
rows=[(i,r) for i,d in enumerate(P["days"]) for r in D[d]["rows"]]
print(len(rows)); print(rows[0][1])
F={}
for i,r in rows:
    for k,v in r[5].items(): F.setdefault(k,[]).append(v)
for k,v in F.items():
    n=sum(x is None for x in v); w=[x for x in v if x is not None]
    if isinstance(w[0],(str,bool)): print(k,n,C.Counter(w).most_common(9))
    else: print(k,n,np.round(np.nanpercentile(np.array(w,float),[0,5,25,50,75,95,100]),3), len(set(w)))
B={}
for i,r in rows: B.setdefault(r[1],[]).append((i,float(r[3][0]),float(r[3][3]),float(r[3][4]),float(r[3][10])))
print("book n days own% avg | win8 win10 | halves avg")
for b,v in sorted(B.items(), key=lambda z:-np.mean([x[1] for x in z[1]])):
    a=np.array(v)
    print(f"{b:22}{len(a):4}{len(set(a[:,0])):3} {100*(a[:,1]>0).mean():4.0f} {a[:,1].mean():+6.2f} | s8 {100*(a[:,2]>0).mean():3.0f} {a[:,2].mean():+.1f} s10 {100*(a[:,3]>0).mean():3.0f} {a[:,3].mean():+.1f} s10/10 {a[:,4].mean():+.1f} | {a[a[:,0]<15,1].mean():+.1f} {a[a[:,0]>=15,1].mean():+.1f}")
