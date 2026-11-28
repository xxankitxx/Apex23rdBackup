"""score the verify.py outputs: base vs claim, delays, nulls, concentration. Writes verdict.json here."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import arena
from verify import exp_days, SEEDS, LAGS

SPL = ("found", "judged", "window")
DAYS = {sp: exp_days(sp) for sp in SPL}
C = arena.champion_trades()


def st(T, sp, pooled=False):
    days = DAYS[sp]
    Tt = T[T.split == sp] if len(T) else T
    s = arena.stats(Tt, days)
    if pooled:
        Ct = C[C.day.isin(days)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        s["pooled_gain"] = round(arena.stats(both, days).get("day_sum", 0) - arena.stats(Ct, days).get("day_sum", 0), 1)
    return s


def load(k):
    p = os.path.join(HERE, f"T_{k}.parquet")
    return pd.read_parquet(p) if os.path.exists(p) else pd.DataFrame()


res = {}
B = load("base")
res["base"] = {sp: st(B, sp, pooled=True) for sp in SPL}
for l in LAGS:
    res[f"lag{l}"] = {sp: st(load(f"lag{l}"), sp) for sp in SPL}
for m in ("act", "near", "side"):
    per = {sp: [st(load(f"null_{m}_{s}"), sp) for s in SEEDS] for sp in SPL}
    res[f"null_{m}"] = {sp: dict(per_trade_mean=round(float(np.mean([x.get("per_trade", 0) for x in v])), 2),
                                 per_trade_sd=round(float(np.std([x.get("per_trade", 0) for x in v], ddof=1)), 2),
                                 day_sum_mean=round(float(np.mean([x.get("day_sum", 0) for x in v])), 1),
                                 day_sum_sd=round(float(np.std([x.get("day_sum", 0) for x in v], ddof=1)), 1),
                                 day_sums=[x.get("day_sum", 0) for x in v], per_trades=[x.get("per_trade", 0) for x in v],
                                 trades=[x.get("trades", 0) for x in v]) for sp, v in per.items()}

# concentration over found + judged
FJ = B[B.split.isin(["found", "judged"])].copy()
tot = res["base"]["found"]["day_sum"] + res["base"]["judged"]["day_sum"]
top = FJ.sort_values("ret", ascending=False).head(5)
res["top5"] = top[["day", "i_in", "side", "ret", "why", "split"]].to_dict("records")
res["top5_ret_sum"] = round(float(top.ret.sum()), 1)
res["top5_share_pct_of_daysum"] = round(100 * float(top.ret.sum()) / tot, 1) if tot else None
rest = FJ.drop(top.index)
ds_rest = sum(arena.stats(rest[rest.split == sp], DAYS[sp]).get("day_sum", 0) for sp in ("found", "judged"))
res["day_sum_without_top5"] = round(ds_rest, 1)
res["top5_share_pct_dropout"] = round(100 * (tot - ds_rest) / tot, 1) if tot else None
res["fj_trades"] = int(len(FJ)); res["fj_day_sum"] = round(tot, 1); res["fj_sum_ret"] = round(float(FJ.ret.sum()), 1)
res["median_ret"] = round(float(FJ.ret.median()), 2)
res["why_counts"] = FJ.why.value_counts().to_dict()
# best day share
dd = FJ.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).sort_values(ascending=False)
res["best_days"] = {k: round(v, 1) for k, v in dd.head(3).items()}
res["day_sum_without_best_day"] = round(float(dd.iloc[1:].sum()), 1)

# claim match
A = os.path.join(HERE, "A_evaluate.csv")
if os.path.exists(A):
    res["evaluate"] = pd.read_csv(A).to_dict("records")
json.dump(res, open(os.path.join(HERE, "verdict.json"), "w"), indent=1, default=str)
for k, v in res.items():
    print(k, json.dumps(v, default=str))
