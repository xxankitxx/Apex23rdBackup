import pickle, numpy as np, math
tr=pickle.load(open("out/trades_B0.pkl","rb"))
for t in tr:
    t["z_imp"]=t["rng"]/(1.596*t["sig_iv"]*math.sqrt(45)); t["rv_iv"]=t["sig"]/t["sig_iv"]
    t["favz"]=t["fav30"]/(t["sig"]*math.sqrt(30))
S={"H1":[t for t in tr if t["kind"]=="hist" and t["day"]<"2025-11-01"],"H2":[t for t in tr if t["kind"]=="hist" and "2025-11-01"<=t["day"]<"2026-10-17"],"R":[t for t in tr if t["kind"]=="real"]}
print("== calibration of the driftless first-passage model (baseline bracket) ==")
for s,x in S.items():
    pt=np.mean([t["fp_p_tgt"] for t in x]); ps=np.mean([t["fp_p_stop"] for t in x])
    at=np.mean([t["why"]=="TARGET" for t in x]); as_=np.mean([t["why"]=="STOP" for t in x])
    print(s,len(x),"pred tgt %.3f actual %.3f | pred stop %.3f actual %.3f | mean fav30 pts %.2f  favz %.3f  mean need a %.0f b %.0f sig %.1f"%(pt,at,ps,as_,np.mean([t["fav30"] for t in x]),np.mean([t["favz"] for t in x]),np.mean([t["fp_a"] for t in x]),np.mean([t["fp_b"] for t in x]),np.mean([t["sig"] for t in x])))
print("-- by predicted p_tgt bin (all hist) --")
H=S["H1"]+S["H2"]
p=np.array([t["fp_p_tgt"] for t in H]); y=np.array([t["why"]=="TARGET" for t in H]); r=np.array([t["ret"] for t in H]); st=np.array([t["why"]=="STOP" for t in H]); ps=np.array([t["fp_p_stop"] for t in H])
for lo,hi in [(0,.1),(.1,.15),(.15,.2),(.2,.25),(.25,.3),(.3,.4),(.4,1)]:
    m=(p>=lo)&(p<hi)
    if m.sum(): print(f"p_tgt {lo:.2f}-{hi:.2f} n {m.sum():3d} pred {p[m].mean():.3f} actual {y[m].mean():.3f} | stop pred {ps[m].mean():.3f} actual {st[m].mean():.3f} | mean ret {r[m].mean():+.2f}")
def bins(name, qs=(0,.2,.4,.6,.8,1.0)):
    print(f"-- {name}: quintiles fixed on H1, mean ret / win% / n per split --")
    v1=np.array([t[name] for t in S["H1"]]); edges=np.quantile(v1,qs); edges[0]=-1e9; edges[-1]=1e9
    for i in range(len(edges)-1):
        row=f"  [{edges[i]:8.2f},{edges[i+1]:8.2f})"
        for s,x in S.items():
            sel=[t for t in x if edges[i]<=t[name]<edges[i+1]]
            if sel: row+=f" | {s} n{len(sel):3d} {np.mean([t['ret'] for t in sel]):+5.2f} w{100*np.mean([t['ret']>0 for t in sel]):3.0f} favz{np.mean([t['favz'] for t in sel]):+.2f}"
            else: row+=f" | {s} n  0"
        print(row)
for f in ("z_imp","rng","rv_iv","sig","sig_iv","gt","f","mins","delta","fp_z"):
    if f=="delta":
        for t in tr: t["delta"]=abs(t["delta"])
    bins(f)
