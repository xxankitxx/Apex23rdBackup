import pandas as pd, numpy as np
comp = lambda r: 100 * (np.prod(1 + np.asarray(r) / 100) - 1)
for n in ("F1_xmom", "F3_xmom_orfade"):
    T = pd.read_parquet(rf"D:\ApexOptions\data\research\14nov\agents\expiry\final_{n}_trades.parquet")
    T["mon"] = T.day.str[:7]
    g = T.groupby("mon").agg(trades=("ret", "size"), per_trade=("ret", "mean"), win=("ret", lambda r: round(100 * (r > 0).mean())), days=("day", "nunique"))
    g["day_sum"] = T.groupby(["mon", "day"]).ret.apply(comp).groupby("mon").sum()
    print(n); print(g.round(1).to_string())
    print(T.groupby(["split", "why"]).ret.agg(["count", "mean"]).round(1).to_string())
