import os, numpy as np, pandas as pd
OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"
T = pd.read_parquet(os.path.join(OUT, "x2_dayx.parquet"))
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400)
def agg(g):
    r = g.ret
    return pd.Series(dict(n=len(r), mean=round(r.mean(), 2), win=round(100 * (r > 0).mean()), t=round(r.mean() / (r.std(ddof=1) / np.sqrt(len(r))), 2) if len(r) > 2 else np.nan))
T["kb"] = pd.cut(T.k, [0, 20, 45, 60, 90, 120, 180, 240, 330], right=False)
T["ab"] = pd.cut(T.age, [-1, 2, 5, 10, 20, 40, 400])
B = T[T.exitv == "base"]
print(T.groupby(["exitv", "kb"]).apply(agg).unstack("exitv").to_string())
print(B.groupby(["ab"]).apply(agg).to_string())
print(B[B.k >= 60].groupby(["ab"]).apply(agg).to_string())
print(B.groupby(["kb", "ab"]).apply(agg)["mean"].unstack().to_string())
print(B.groupby(["kb", "ab"]).apply(agg)["n"].unstack().to_string())
B2 = B[B.k >= 60].copy(); B2["nb"] = np.minimum(B2.nth, 4)
print(B2.groupby("nb").apply(agg).to_string())
B2["rb"] = pd.qcut(B2.rng, 3)
print(B2.groupby("rb").apply(agg).to_string())
B2["mvb"] = pd.cut(B2.mv * B2.dirn, [-9, 0, 0.3, 0.6, 9])
print(B2.groupby("mvb").apply(agg).to_string())
print(B2.groupby("side").apply(agg).to_string())
B2["mon"] = B2.day.str[:7]
print(B2[B2.age >= 10].groupby("mon").apply(agg).to_string())
