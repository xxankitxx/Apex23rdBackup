import os, sys, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd, arena, lab1s
exec(open("score_tp20.py").read().split("KEEP =")[0].split("SEEDS =")[0])
def dd_list(sp, typ):
    days = arena.sessions(sp)
    return [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]
DL = {(sp, t): dd_list(sp, t) for sp in ("found", "judged", "window") for t in ("normal", "expiry")}
B = pd.read_parquet("tp20_T_base.parquet")
def st(T, sp, t, price=None):
    days = DL[(sp, t)]
    if price is not None:
        days = sorted(set(B[(B.price == price) & B.day.isin(days)].day))
    s = arena.stats(T[T.day.isin(days)] if len(T) else T, days)
    return (s.get("trades"), s.get("per_trade"), s.get("day_sum"), s.get("t"))
F = pd.read_parquet("tp20b_T_flip.parquet")
L = {s: pd.read_parquet(f"tp20b_T_loc_{s}.parquet") for s in (3, 5, 8)}
NT = {s: pd.read_parquet(f"tp20_T_null_tag_{s}.parquet") for s in (7, 19, 31, 43, 59)}
for sp in ("found", "judged", "window"):
    for t in ("normal", "expiry"):
        print(sp, t, "idea", st(B, sp, t), "flip", st(F, sp, t), "local", [st(L[s], sp, t)[1:3] for s in L])
# judged normal on realiv-priced sessions only
for sp in ("found", "judged"):
    print(sp, "normal realiv-only: idea", st(B, sp, "normal", "realiv"), "null_tag", [st(NT[s], sp, "normal", "realiv")[1:3] for s in NT],
          "local", [st(L[s], sp, "normal", "realiv")[1:3] for s in L])
fit = pd.read_csv("tp20b_fit.csv"); print("fit exact", (fit.k == fit.got).mean(), "short", (fit.got < fit.k).sum())
