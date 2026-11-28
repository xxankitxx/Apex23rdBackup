import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
pd.set_option("display.width", 250)
T = pd.read_parquet("tr_repro.parquet")
FJ = T[T.split.isin(["found", "judged"])].copy()
def daysum(x):
    return x.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).sum()
tot = daysum(FJ)
top = FJ.sort_values("ret", ascending=False).head(5)
print("total day_sum found+judged", round(tot, 1), "top5 rets", top.ret.round(1).tolist(), "sum", round(top.ret.sum(), 1),
      "share %", round(100 * top.ret.sum() / tot, 1))
rest = FJ.drop(top.index)
print("day_sum without top5 trades", round(daysum(rest), 1), "per_trade without top5", round(rest.ret.mean(), 2))
print(top[["day", "split", "i_in", "i_out", "side", "tag", "ret", "why", "price", "minute", "dte"]].to_string())
for sp in ("found", "judged", "window"):
    x = T[T.split == sp]
    print(sp, "median ret", round(x.ret.median(), 2), "by price:", x.groupby("price").ret.agg(["size", "mean"]).round(2).to_dict("index"))
    print("  by tag:", x.groupby("tag").ret.agg(["size", "mean"]).round(2).to_dict("index"))
    print("  by side:", x.groupby("side").ret.agg(["size", "mean"]).round(2).to_dict("index"))
T["mon"] = T.day.str[:7]
print(T.groupby("mon").ret.agg(["size", "mean", "sum"]).round(2).to_string())
# median-day / trimmed checks
for sp in ("found", "judged"):
    x = T[T.split == sp].ret.sort_values()
    print(sp, "trimmed mean (drop top & bottom 5%)", round(x.iloc[int(.05 * len(x)):int(.95 * len(x))].mean(), 2))
