"""concentration (5 best trades' share of found+judged day_sum), first-hour split, null means."""
import os, sys
sys.path.insert(0, r"D:/ApexOptions/data/research/14nov/work"); sys.path.insert(0, r"D:/ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s
HERE = os.path.dirname(os.path.abspath(__file__))
T = pd.read_parquet(os.path.join(HERE, "idea_trades.parquet"))
def dd_(sp, typ):
    days = arena.sessions(sp)
    return [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
def dsum(X, days):
    return arena.stats(X, days).get("day_sum", 0.0)
for typ in ("normal", "expiry", "both"):
    types = ("normal", "expiry") if typ == "both" else (typ,)
    days = sum([dd_(sp, t) for sp in ("found", "judged") for t in types], [])
    X = T[T.day.isin(days)].reset_index(drop=True)
    tot = dsum(X, days)
    top = X.ret.nlargest(5)
    rem = dsum(X.drop(top.index), days)
    print(f"{typ}: trades {len(X)} day_sum {tot:.1f}; top5 rets {top.round(1).tolist()} sum {top.sum():.1f} -> "
          f"sum-share {100*top.sum()/tot:.1f}%; day_sum without top5 {rem:.1f} -> removal-share {100*(tot-rem)/tot:.1f}%")
# first hour (champion side kept) vs after
for sp in ("found", "judged", "window"):
    days = dd_(sp, "normal")
    X = T[T.day.isin(days)]
    fh = X[(X.i_in - 1) < 3600]; lt = X[(X.i_in - 1) >= 3600]
    print(sp, "normal first-hour n", len(fh), "mean", round(fh.ret.mean(), 2), "sum", round(fh.ret.sum(), 1),
          "| after n", len(lt), "mean", round(lt.ret.mean(), 2), "sum", round(lt.ret.sum(), 1), "| PE share", round((X.side == "PE").mean(), 2))
R = pd.read_csv(os.path.join(HERE, "v2_tests.csv"))
R["fam"] = R.variant.str.split("_").str[0]
S = R[R.fam.isin(["nullA", "nullB"])].groupby(["fam", "split", "days"]).agg(pt_mean=("per_trade", "mean"), pt_sd=("per_trade", "std"),
     ds_mean=("day_sum", "mean"), ds_sd=("day_sum", "std"), ds_max=("day_sum", "max"), n_mean=("trades", "mean")).round(2)
print(S.to_string())
