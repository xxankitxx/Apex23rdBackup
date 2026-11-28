"""Summaries of v1_all.py outputs: idea vs delays vs nulls, concentration, by tag / side / minute. Read-only."""
import os, sys, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_rows", 500)
RR = pd.read_csv(os.path.join(HERE, "res_all.csv"))
R = RR[RR.days == "normal"].copy()
SEEDS = [11, 23, 37, 41, 53]
out = {}
for sp in ("found", "judged", "window"):
    x = R[R.split == sp].set_index("idea")
    idea = x.loc["idea"]
    row = dict(idea=dict(per_trade=idea.per_trade, day_sum=idea.day_sum, trades=int(idea.trades), t=idea.t, pooled_gain=idea.pooled_gain))
    for fam in ("nullA", "nullAseq", "nullB", "zoh_nullA"):
        ks = [f"{fam}_{s}" for s in SEEDS]
        y = x.loc[ks]
        row[fam] = dict(per_trade_mean=round(y.per_trade.mean(), 2), per_trade_sd=round(y.per_trade.std(ddof=1), 2),
                        per_trade_max=round(y.per_trade.max(), 2), day_sum_mean=round(y.day_sum.mean(), 1),
                        day_sum_sd=round(y.day_sum.std(ddof=1), 1), day_sum_max=round(y.day_sum.max(), 1),
                        trades_mean=round(y.trades.mean(), 1), pooled_gain_mean=round(y.pooled_gain.mean(), 1))
    for k in ("d30", "d120", "zoh_idea"):
        z = x.loc[k]
        row[k] = dict(per_trade=z.per_trade, day_sum=z.day_sum, trades=int(z.trades), t=z.t, winners=z.winners, pooled_gain=z.pooled_gain)
    out[sp] = row
print(json.dumps(out, indent=1, default=float))

T = pd.read_parquet(os.path.join(HERE, "tr_idea.parquet"))
FJ = T[T.split.isin(["found", "judged"])].copy()
def daysum(x):
    return x.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).sum()
tot = daysum(FJ)
top = FJ.sort_values("ret", ascending=False).head(5)
rest = FJ.drop(top.index)
conc = dict(total_day_sum_FJ=round(tot, 1), top5_rets=top.ret.round(1).tolist(), top5_sum=round(top.ret.sum(), 1),
            top5_share_pct=round(100 * top.ret.sum() / tot, 1), day_sum_without_top5=round(daysum(rest), 1),
            per_trade_without_top5=round(rest.ret.mean(), 2), share_by_removal_pct=round(100 * (tot - daysum(rest)) / tot, 1))
print(json.dumps(conc, indent=1))
print(top[["day", "split", "i_in", "i_out", "side", "tag", "ret", "why", "price", "minute"]].to_string())
for sp in ("found", "judged", "window"):
    x = T[T.split == sp]
    print(sp, "median", round(x.ret.median(), 2), "by tag", x.groupby("tag").ret.agg(["size", "mean"]).round(2).to_dict("index"),
          "by side", x.groupby("side").ret.agg(["size", "mean"]).round(2).to_dict("index"), "by price", x.price.value_counts().to_dict())
    print("   trades/day dist", x.groupby("day").size().value_counts().to_dict(), "entry hour", (9.25 + x.i_in / 3600).astype(int).value_counts().sort_index().to_dict())
    print("   trimmed mean (5%)", round(x.ret.sort_values().iloc[int(.05 * len(x)):int(.95 * len(x))].mean(), 2), "why", x.why.value_counts().to_dict())
json.dump(dict(summary=out, concentration=conc), open(os.path.join(HERE, "v2_summary.json"), "w"), indent=1, default=float)
