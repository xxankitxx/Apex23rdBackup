"""Concentration of qxf_n3 (found + judged): the 5 best trades' share of the total day_sum; and the day_sum without them."""
import os, sys
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
pd.set_option("display.width", 250)
V = r"D:\ApexOptions\data\research\14nov\agents\_verify\opening\qxf_n3"
def daysum(x):
    return x.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).sum()
for f in ("tr_repro.parquet", "tr_idea.parquet"):
    T = pd.read_parquet(os.path.join(V, f))
    FJ = T[T.split.isin(["found", "judged"])].copy()
    tot = daysum(FJ)
    top = FJ.sort_values("ret", ascending=False).head(5)
    rest = FJ.drop(top.index)
    print(f, "n", len(FJ), "total day_sum", round(tot, 1), "top5 rets", top.ret.round(1).tolist(), "sum", round(top.ret.sum(), 1),
          "share % (sum of top5 rets / total)", round(100 * top.ret.sum() / tot, 1),
          "| day_sum without top5", round(daysum(rest), 1), "share % (removal)", round(100 * (tot - daysum(rest)) / tot, 1),
          "| per_trade without top5", round(rest.ret.mean(), 2))
    print(top[["day", "split", "i_in", "i_out", "side", "ret", "why", "price", "minute"]].to_string(index=False))
    for sp in ("found", "judged", "window"):
        x = T[T.split == sp]
        if not len(x):
            continue
        r = x.ret.sort_values()
        print(f"  {sp}: median {x.ret.median():.2f} trimmed5% {r.iloc[int(.05*len(r)):int(.95*len(r))].mean():.2f}",
              "by side", x.groupby("side").ret.agg(["size", "mean"]).round(2).to_dict("index"),
              "by price", x.groupby("price").ret.agg(["size", "mean"]).round(2).to_dict("index"))
    T["mon"] = T.day.str[:7]
    print(T.groupby("mon").ret.agg(["size", "mean", "sum"]).round(2).T.to_string())
