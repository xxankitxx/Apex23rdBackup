"""verdict numbers from v_all.py outputs: reproduction vs the claim file, delays, nulls, concentration."""
import os, sys, json
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
R = pd.read_csv(os.path.join(HERE, "v_stats.csv"))
SEEDS = [11, 23, 37, 41, 53]
pd.set_option("display.width", 250)

# 1) trade-by-trade against the claimant's saved trades
CT = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\r2_four_year_proof\final_trades_orbfade.parquet")
MT = pd.read_parquet(os.path.join(HERE, "t_idea.parquet"))
j = CT.merge(MT, on=["day", "i_in", "side"], how="outer", suffixes=("_c", "_m"), indicator=True)
print("claim vs mine, trade match:", j._merge.value_counts().to_dict(),
      " max |ret diff| on matched:", float((j.ret_c - j.ret_m).abs().max()))

# 2) nulls: mean / sd over the 5 seeds, idea margin in null-sd units
out = {}
for sp in ("found", "judged", "window"):
    idea = R[(R["var"] == "idea") & (R.split == sp)].iloc[0]
    o = dict(idea=dict(trades=int(idea.trades), per_day=idea.per_day, winners=idea.winners, per_trade=idea.per_trade,
                       day_sum=idea.day_sum, t=idea.t, pooled_gain=idea.pooled_gain))
    for v in ("d30", "d120"):
        x = R[(R["var"] == v) & (R.split == sp)].iloc[0]
        o[v] = dict(trades=int(x.trades), per_trade=x.per_trade, day_sum=x.day_sum, t=x.t, winners=x.winners)
    for nk in ("nemp", "nsame", "nuni"):
        x = R[R["var"].isin([f"{nk}_{s}" for s in SEEDS]) & (R.split == sp)]
        o[nk] = dict(per_trade_mean=round(x.per_trade.mean(), 2), per_trade_sd=round(x.per_trade.std(ddof=1), 2),
                     day_sum_mean=round(x.day_sum.mean(), 1), day_sum_sd=round(x.day_sum.std(ddof=1), 1),
                     t_mean=round(x.t.mean(), 2), winners_mean=round(x.winners.mean(), 1),
                     per_trade_seeds=x.per_trade.round(2).tolist(), day_sum_seeds=x.day_sum.round(1).tolist(),
                     z_per_trade=round((idea.per_trade - x.per_trade.mean()) / x.per_trade.std(ddof=1), 2),
                     z_day_sum=round((idea.day_sum - x.day_sum.mean()) / x.day_sum.std(ddof=1), 2))
    out[sp] = o
print(json.dumps(out, indent=1))

# 3) concentration: share of found+judged day_sum from the 5 best trades
FJ = MT[MT.split.isin(["found", "judged"])]
tot = float(R[(R["var"] == "idea") & R.split.isin(["found", "judged"])].day_sum.sum())
top5 = float(FJ.ret.nlargest(5).sum())
print(f"found+judged day_sum {tot:.1f}; 5 best trades {top5:.1f} -> {100 * top5 / tot:.0f} %;"
      f" without them per_trade {FJ.ret.drop(FJ.ret.nlargest(5).index).mean():.2f}")
print("best 5:", FJ.nlargest(5, "ret")[["day", "i_in", "side", "ret", "why"]].to_string(index=False))

# 4) day-clustered paired test: idea vs the matched-time null, same days (per-day difference, averaged over seeds)
for sp in ("found", "judged"):
    a = MT[MT.split == sp].groupby("day").ret.sum()
    nn = []
    for s in SEEDS:
        n = pd.read_parquet(os.path.join(HERE, f"t_nemp_{s}.parquet"))
        nn.append(n[n.split == sp].groupby("day").ret.sum())
    nb = pd.concat(nn, axis=1).fillna(0).mean(axis=1)
    idx = a.index.union(nb.index)
    dlt = a.reindex(idx).fillna(0) - nb.reindex(idx).fillna(0)
    print(f"{sp}: idea minus matched-time null per day {dlt.mean():.2f}, t {dlt.mean() / (dlt.std(ddof=1) / np.sqrt(len(dlt))):.2f}, n {len(dlt)}")

# 5) by entry time: signals at exactly 09:30:00 (the 5-s EMA already outside the range) vs later breaks
MT["early"] = np.where(MT.i_in <= 901, "at_0930", np.where(MT.i_in <= 1800, "0930_0945", "after_0945"))
print(MT[MT.split.isin(["found", "judged"])].groupby(["split", "early"]).ret.agg(["count", "mean", "sum"]).round(2).to_string())
json.dump(out, open(os.path.join(HERE, "v_summary.json"), "w"), indent=1)
