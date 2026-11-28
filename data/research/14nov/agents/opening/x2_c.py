import os, numpy as np, pandas as pd
OUT = r"D:\ApexOptions\data\research\14nov\agents\opening"
T = pd.read_parquet(os.path.join(OUT, "x2_dayx.parquet"))
T["z"] = T.rng / np.sqrt(T.k / 375.0)
T["dm"] = T.mv * T.dirn
pd.set_option("display.width", 250)
for xn in ("base",):
    B = T[T.exitv == xn]
    print("quantiles of z:", B.z.quantile([.1, .25, .5, .75, .9]).round(2).to_dict())
    rows = []
    for Z in (1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.4, 99):
        r = {"Zcap": Z}
        for k0 in (10, 20, 30, 45, 60, 90):
            s = B[(B.k >= k0) & (B.z <= Z)]
            r[k0] = f"{s.ret.mean():+.2f} ({len(s)}, t {s.ret.mean() / (s.ret.std() / np.sqrt(len(s))):.1f})"
        rows.append(r)
    print(pd.DataFrame(rows).to_string(index=False))
    # by time bins at Z<=1.6
    s = B[B.z <= 1.6].copy(); s["kb"] = pd.cut(s.k, [0, 20, 45, 60, 90, 120, 180, 240, 330], right=False)
    print(s.groupby("kb").ret.agg(["size", "mean"]).round(2).to_string())
    s = B[B.z > 1.6].copy(); s["kb"] = pd.cut(s.k, [0, 20, 45, 60, 90, 120, 180, 240, 330], right=False)
    print("z>1.6", s.groupby("kb").ret.agg(["size", "mean"]).round(2).to_string())
    s = B[(B.z <= 1.6) & (B.k >= 20)]
    print("nth:", s.assign(nb=np.minimum(s.nth, 5)).groupby("nb").ret.agg(["size", "mean"]).round(2).to_string())
    print("month:", s.assign(m=s.day.str[:7]).groupby("m").ret.agg(["size", "mean"]).round(2).to_string())
    print("days with any:", s.day.nunique())
