"""score the v1 pass: per split (normal + expiry combined, and by type), delays, nulls, concentration, per unit."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = [11, 23, 37, 41, 53]
E = pd.read_csv(os.path.join(HERE, "v1_days.csv"))
C = arena.champion_trades()          # cached file, read only (exists)


def tr(k):
    p = os.path.join(HERE, f"v1_tr_{k}.parquet")
    return pd.read_parquet(p)


def st(T, sp, typ=None, pooled=False):
    dd = E[(E.split == sp) & ((E.typ == typ) if typ else True)].day.tolist()
    s = arena.stats(T, dd)
    s = {k: s.get(k) for k in ("trades", "per_day", "winners", "per_trade", "day_sum", "t")}
    if pooled:
        Ct = C[C.day.isin(dd)]
        Tt = T[T.day.isin(dd)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        s["pooled_gain"] = round(arena.stats(both, dd).get("day_sum", 0) - arena.stats(Ct, dd).get("day_sum", 0), 1)
        s["champ_day_sum"] = arena.stats(Ct, dd).get("day_sum", 0)
    return s


rows = []
I = tr("idea")
for sp in ("found", "judged", "window"):
    rows.append(dict(vv="idea", split=sp, typ="all", **st(I, sp, pooled=True)))
    for typ in ("normal", "expiry"):
        rows.append(dict(vv="idea", split=sp, typ=typ, **st(I, sp, typ, pooled=True)))
for k in ("d30", "d120"):
    T = tr(k)
    for sp in ("found", "judged", "window"):
        rows.append(dict(vv=k, split=sp, typ="all", **st(T, sp)))
        for typ in ("normal", "expiry"):
            rows.append(dict(vv=k, split=sp, typ=typ, **st(T, sp, typ)))
for nm in ("nA", "nB"):
    for s in SEEDS:
        T = tr(f"{nm}{s}")
        for sp in ("found", "judged", "window"):
            rows.append(dict(vv=f"{nm}{s}", split=sp, typ="all", **st(T, sp)))
            for typ in ("normal", "expiry"):
                rows.append(dict(vv=f"{nm}{s}", split=sp, typ=typ, **st(T, sp, typ)))
R = pd.DataFrame(rows)
R.to_csv(os.path.join(HERE, "v2_res.csv"), index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30, "display.max_rows", 500):
    print(R[R.vv.isin(["idea", "d30", "d120"])].to_string(index=False))
    for nm in ("nA", "nB"):
        Z = R[R.vv.str.startswith(nm)]
        g = Z.groupby(["split", "typ"])[["trades", "per_day", "winners", "per_trade", "day_sum", "t"]].agg(["mean", "std"]).round(2)
        print("\nnull", nm, "(mean, sd over 5 seeds)"); print(g.to_string())

# concentration: found + judged
FJ = I[I.split.isin(["found", "judged"])].copy()
dd = E[E.split.isin(["found", "judged"])].day.tolist()


def dsum(T):
    return arena.stats(T, dd).get("day_sum", 0.0)


tot = dsum(FJ)
top = FJ.sort_values("ret", ascending=False).head(5)
without = dsum(FJ.drop(top.index))
print("\nconcentration found+judged: total day_sum", round(tot, 1), "top5 rets", top.ret.round(1).tolist(),
      "sum", round(top.ret.sum(), 1), "share(sum/total)", round(100 * top.ret.sum() / tot, 1),
      "day_sum without top5", round(without, 1), "share(removal)", round(100 * (tot - without) / tot, 1))
print(top[["day", "tag", "side", "ret", "why", "split"]].to_string(index=False))

# per unit (tag) breakdown: trades, mean ret, sum ret per split
I["unit"] = I.tag.str.split(":").str[1:4].str.join(":")
u = I.groupby(["unit", "split"]).ret.agg(["count", "mean", "sum"]).round(2).unstack("split")
with pd.option_context("display.width", 250, "display.max_columns", 30):
    print("\nper unit (trade-ret count / mean / sum by split):"); print(u.to_string())
# time of day
I["hour"] = (I.i_in // 3600)
print("\nby hour-from-open, mean ret per split:"); print(I.groupby(["hour", "split"]).ret.agg(["count", "mean"]).round(2).unstack("split").to_string())
# null count match
for nm in ("nA", "nB"):
    for s in SEEDS[:1]:
        T = tr(f"{nm}{s}")
        print(nm, s, "null trades", len(T), "idea trades", len(I))
