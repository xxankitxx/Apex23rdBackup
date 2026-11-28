import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = json.load(open(os.path.join(HERE, "pass_meta.json")))["seeds"]
R = pd.read_csv(os.path.join(HERE, "R_evaluate.csv"))
cols = ["split", "days", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "pooled_gain", "champ_day_sum", "pooled_day_sum"]
print(R[cols].to_string(index=False))


def ndays(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


DD = {sp: ndays(sp) for sp in ("found", "judged", "window")}
T = {k: pd.read_parquet(os.path.join(HERE, f"trades_{k}.parquet")) for k in ["base", "d30", "d120"] + [f"{h}{s}" for h in "UT" for s in SEEDS]}
Tev = pd.read_parquet(os.path.join(HERE, "trades_idea.parquet"))
# consistency: my pass's base trades == the harness's own evaluate trades
a = Tev[["day", "i_in", "side", "ret"]].sort_values(["day", "i_in"]).reset_index(drop=True)
b = T["base"][["day", "i_in", "side", "ret"]].sort_values(["day", "i_in"]).reset_index(drop=True)
print("base == evaluate trades:", len(a) == len(b) and bool((a.values == b.values).all()) if len(a) == len(b) else (len(a), len(b)))


def st(df, sp):
    s = arena.stats(df[df.split == sp] if len(df) else df, DD[sp])
    return {k: s.get(k) for k in ("trades", "per_day", "winners", "per_trade", "day_sum", "t")}


res = {}
for sp in ("found", "judged", "window"):
    res[sp] = {k: st(v, sp) for k, v in T.items()}
    print(f"\n== {sp} ({len(DD[sp])} normal days)")
    for k in ("base", "d30", "d120"):
        print(f"  {k:6s}", res[sp][k])
    for h in "UT":
        pt = np.array([res[sp][f"{h}{s}"]["per_trade"] for s in SEEDS], float)
        ds = np.array([res[sp][f"{h}{s}"]["day_sum"] for s in SEEDS], float)
        nt = np.array([res[sp][f"{h}{s}"]["trades"] for s in SEEDS], float)
        ce = [float((T[f"{h}{s}"].query("split == @sp").side == "CE").mean()) for s in SEEDS]
        res[sp][f"null{h}"] = dict(per_trade_mean=round(pt.mean(), 2), per_trade_sd=round(pt.std(ddof=1), 2), day_sum_mean=round(ds.mean(), 1),
                                   day_sum_sd=round(ds.std(ddof=1), 1), trades_mean=round(nt.mean(), 1), ce_share=round(float(np.mean(ce)), 3),
                                   per_trade=list(pt), day_sum=list(ds))
        print(f"  null{h}", {k: v for k, v in res[sp][f'null{h}'].items()})
    bt = T["base"].query("split == @sp")
    if len(bt):
        print("  idea CE share", round(float((bt.side == "CE").mean()), 3), " per-trade SE", round(bt.ret.std(ddof=1) / np.sqrt(len(bt)), 2))
        for h in "UT":
            se = bt.ret.std(ddof=1) / np.sqrt(len(bt))
            z = (bt.ret.mean() - res[sp][f"null{h}"]["per_trade_mean"]) / se
            res[sp][f"z_vs_null{h}"] = round(float(z), 2)
            print(f"  idea vs null{h}: per-trade gap {bt.ret.mean() - res[sp][f'null{h}']['per_trade_mean']:.2f}, z (idea SE) {z:.2f}")

# concentration on found + judged
fj = T["base"][T["base"].split.isin(["found", "judged"])].copy()
days_fj = DD["found"] + DD["judged"]


def dsum(df):
    s = arena.stats(df, days_fj)
    return s.get("day_sum", 0.0)


tot = dsum(fj)
top5 = fj.sort_values("ret", ascending=False).head(5)
wo = dsum(fj.drop(top5.index))
print("\nconcentration: total day_sum found+judged", tot, " without top-5", wo, " share", round(100 * (tot - wo) / tot, 1) if tot else None)
print(" top-5 trades:\n", top5[["day", "split", "side", "i_in", "ret", "why"]].to_string(index=False))
print(" sum of top-5 rets / total day_sum", round(100 * top5.ret.sum() / tot, 1) if tot else None)
res["concentration"] = dict(total=tot, without_top5=wo, share=round(100 * (tot - wo) / tot, 1) if tot else None)
# per split without top-5 of that split
for sp in ("found", "judged"):
    b = T["base"].query("split == @sp")
    t5 = b.sort_values("ret", ascending=False).head(5)
    print(f" {sp}: day_sum {arena.stats(b, DD[sp])['day_sum']}  without its top-5 {arena.stats(b.drop(t5.index), DD[sp])['day_sum']}")
# hour-of-day of the idea's trades and exit reasons
b = T["base"]
b = b.assign(hr=(b.i_in // 3600 + 9.25).round(0))
print("\nby split / side:\n", b.groupby(["split", "side"]).ret.agg(["count", "mean", "sum"]).round(2))
print("exit reasons:\n", b.groupby(["split", "why"]).ret.agg(["count", "mean"]).round(2))
print("by entry hour (found+judged):\n", b[b.split != "window"].assign(h=(b.i_in // 3600)).groupby("h").ret.agg(["count", "mean"]).round(2))
json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1, default=float)
