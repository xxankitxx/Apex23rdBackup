import os, numpy as np, pandas as pd
OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"
T = pd.read_parquet(os.path.join(OUT, "x2_dayx.parquet"))
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400)
def agg(g):
    r = g.ret
    return pd.Series(dict(n=len(r), mean=round(r.mean(), 2), win=round(100 * (r > 0).mean()), t=round(r.mean() / (r.std(ddof=1) / np.sqrt(len(r))), 2) if len(r) > 2 else np.nan))
T["dm"] = T.mv * T.dirn
for xn in ("base", "h45"):
    B = T[T.exitv == xn]
    print(f"--- {xn}: rows = range-so-far cap (em), cols = earliest minute; cells mean (n)")
    rows = []
    for R in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 9):
        r = {"R": R}
        for k0 in (20, 30, 45, 60, 90):
            s = B[(B.k >= k0) & (B.rng <= R)]
            r[k0] = f"{s.ret.mean():+.2f} ({len(s)}, t {s.ret.mean() / (s.ret.std() / np.sqrt(len(s))):.1f})"
        rows.append(r)
    print(pd.DataFrame(rows).to_string(index=False))
    print(f"--- {xn}: rows = dm cap (move from open in the break direction, em)")
    rows = []
    for Q in (0.2, 0.3, 0.4, 0.5, 0.7, 9):
        r = {"Q": Q}
        for k0 in (20, 30, 45, 60, 90):
            s = B[(B.k >= k0) & (B.dm <= Q)]
            r[k0] = f"{s.ret.mean():+.2f} ({len(s)}, t {s.ret.mean() / (s.ret.std() / np.sqrt(len(s))):.1f})"
        rows.append(r)
    print(pd.DataFrame(rows).to_string(index=False))
B = T[(T.exitv == "base") & (T.k >= 60)]
B["rb"] = pd.cut(B.rng, [0, 0.6, 0.8, 1.0, 9]); B["mb"] = pd.cut(B.dm, [-9, 0.15, 0.3, 0.5, 9])
print(B.groupby(["rb", "mb"]).apply(agg)["mean"].unstack().to_string())
print(B.groupby(["rb", "mb"]).apply(agg)["n"].unstack().to_string())
s = B[B.rng <= 0.8]
print("rng<=0.8 k>=60 by nth:"); print(s.assign(nb=np.minimum(s.nth, 5)).groupby("nb").apply(agg).to_string())
print("by age:"); print(s.assign(ab=pd.cut(s.age, [-1, 2, 10, 40, 400])).groupby("ab").apply(agg).to_string())
print("by dte:"); print(s.groupby("dte").apply(agg).to_string())
print("by side:"); print(s.groupby("side").apply(agg).to_string())
print("by why:"); print(s.groupby("why").apply(agg).to_string())
