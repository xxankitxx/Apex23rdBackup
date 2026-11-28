import numpy as np, pandas as pd, glob
for f in ("trades_found_g1_cont_ZT0_45_A0_1.parquet", "trades_found_g1_cont_ZT0_35_A0_1.parquet", "trades_found_g1_cont_ZT0_35_noIV__control_.parquet"):
    T = pd.read_parquet(f)
    T["mon"] = T.day.str[:7]; T["hr"] = (T.minute // 60 + 9.25).round(0)
    print("==", f, len(T), "mean", round(T.ret.mean(), 2), "price", T.price.value_counts().to_dict())
    print(T.groupby("mon").ret.agg(["count", "mean", "sum"]).round(2).T.to_string())
    print(T.groupby("side").ret.agg(["count", "mean", "sum"]).round(2).T.to_string())
    T["bucket"] = pd.cut(T.minute, [0, 60, 120, 180, 240, 300, 345], labels=["09:15", "10:15", "11:15", "12:15", "13:15", "14:15"])
    print(T.groupby("bucket").ret.agg(["count", "mean", "sum"]).round(2).T.to_string())
    print(T.groupby("why").ret.agg(["count", "mean"]).round(2).T.to_string())
