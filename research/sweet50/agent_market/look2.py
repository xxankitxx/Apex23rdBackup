import sys; sys.path.insert(0,"D:/ApexOptions/research/sweet50")
import bench, numpy as np
P=bench.load(); D=P["data"]
print("all books, every exit: win%, avg, half1, half2")
a=np.array([[float(x) for x in r[3]] for d in P["days"] for r in D[d]["rows"]]); h=np.array([i<15 for i,d in enumerate(P["days"]) for r in D[d]["rows"]])
for j,e in enumerate(bench.EXITS): print(f"{e:24}{100*(a[:,j]>0).mean():4.0f} {a[:,j].mean():+.2f} {a[h,j].mean():+.2f} {a[~h,j].mean():+.2f}")
rows=[r for d in P["days"] for r in D[d]["rows"]]; dy=np.array([i for i,d in enumerate(P["days"]) for r in D[d]["rows"]])
def tab(nm, sel):
    for k in ["rv15_spot","breadth_dir","vix","er60","range_vs_norm","day_move","vwap_side_with","gex_regime","spread_pct","mv300","agree_same","agree_other","regime"]:
        v=[r[5].get(k) for r in rows]; idx=[i for i in np.where(sel)[0] if v[i] is not None]
        if not idx: continue
        if isinstance(v[idx[0]],(str,bool)) or len(set(v[i] for i in idx))<6: gs=[(str(u),[i for i in idx if v[i]==u]) for u in sorted(set(v[i] for i in idx),key=str)]
        else:
            q=np.quantile([v[i] for i in idx],[0,.25,.5,.75,1]); gs=[(f"{q[j]:.2f}..{q[j+1]:.2f}",[i for i in idx if q[j]<=v[i]<=q[j+1]]) for j in range(4)]
        print(nm,k,"|".join(f" {g}: n{len(z)} own {100*(a[z,0]>0).mean():.0f}% {a[z,0].mean():+.1f} ({a[[i for i in z if h[i]],0].mean() if any(h[i] for i in z) else 0:+.1f}/{a[[i for i in z if not h[i]],0].mean() if any(not h[i] for i in z) else 0:+.1f}) s10 {100*(a[z,4]>0).mean():.0f}% {a[z,4].mean():+.1f}" for g,z in gs))
b=np.array([r[1] for r in rows])
tab("ALL",np.ones(len(b),bool)); print()
tab("PB",b=="apex_edge"); print(); tab("ORB",b=="spot_orb45")
print(); print([(i,D[d]["facts"]) for i,d in enumerate(P["days"])])
print("=====")
for z in ["c20_9s","edge_bracket_only","spot_pb45","sq_expand","t28_st20","edge_breakout"]: tab(z,b==z); print()
