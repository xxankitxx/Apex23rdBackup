"""Reads v1_* outputs: delays, random-time null, coin-side null, concentration, per range / month. py -3.13 v2_analyse.py"""
import os, sys, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = [11, 23, 37, 41, 53]
SPL = ("found", "judged", "window")
C = arena.champion_trades()


def dlist(sp):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d)
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


DL = {sp: dlist(sp) for sp in SPL}


def st(T, sp):
    dd = DL[sp]
    Tt = T[T.day.isin(dd)] if len(T) else T
    s = arena.stats(Tt, dd)
    Ct = C[C.day.isin(dd)]
    both = arena.pool(Ct, Tt) if len(Tt) else Ct
    s["pooled_gain"] = round(arena.stats(both, dd).get("day_sum", 0) - arena.stats(Ct, dd).get("day_sum", 0), 1)
    return s


def dsum(T, dd):
    return T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(dd).fillna(0.0)


out = {}
I = pd.read_parquet(os.path.join(HERE, "v1_idea_trades.parquet"))
Dd = pd.read_parquet(os.path.join(HERE, "v1_idea_direct.parquet"))
# the wrapper's direct run_day must equal evaluate's trades
k1 = sorted(zip(I.day, I.i_in, I.side, I.ret.round(6))); k2 = sorted(zip(Dd.day, Dd.i_in, Dd.side, Dd.ret.round(6)))
out["direct_equals_evaluate"] = k1 == k2
out["idea"] = {sp: st(I[I.split == sp], sp) for sp in SPL}
for dname in ("d30", "d120"):
    T = pd.read_parquet(os.path.join(HERE, f"v1_{dname}.parquet"))
    out[dname] = {sp: st(T[T.split == sp], sp) for sp in SPL}
for kind in ("null_time", "null_side"):
    res = {}
    for sp in SPL:
        rows = []
        for s in SEEDS:
            p = os.path.join(HERE, f"v1_{kind}_{s}.parquet")
            T = pd.read_parquet(p) if os.path.exists(p) else pd.DataFrame()
            T = T[T.split == sp] if len(T) else T
            r = st(T, sp); r["seed"] = s
            rows.append(r)
        R = pd.DataFrame(rows)
        res[sp] = dict(seeds=R.to_dict(orient="records"),
                       trades_mean=round(float(R.trades.mean()), 1),
                       per_trade_mean=round(float(R.per_trade.mean()), 2), per_trade_sd=round(float(R.per_trade.std(ddof=1)), 2),
                       day_sum_mean=round(float(R.day_sum.mean()), 1), day_sum_sd=round(float(R.day_sum.std(ddof=1)), 1),
                       day_sum_max=round(float(R.day_sum.max()), 1), pooled_gain_mean=round(float(R.pooled_gain.mean()), 1))
    out[kind] = res
# concentration: share of (found + judged) idea day_sum from its 5 best trades and 5 best days
FJ = I[I.split.isin(["found", "judged"])]
tot = out["idea"]["found"]["day_sum"] + out["idea"]["judged"]["day_sum"]
top5 = FJ.nlargest(5, "ret")
out["top5_trades"] = top5[["day", "split", "tag", "side", "ret"]].to_dict(orient="records")
out["top5_trade_share_pct"] = round(100 * float(top5.ret.sum()) / tot, 1) if tot else None
dsa = pd.concat([dsum(I[I.split == sp], DL[sp]) for sp in ("found", "judged")])
out["top5_day_share_pct"] = round(100 * float(dsa.nlargest(5).sum()) / float(dsa.sum()), 1)
out["fj_day_sum"] = round(tot, 1); out["fj_ex_top5_trades"] = round(tot - float(top5.ret.sum()), 1)
for sp in SPL:
    T = I[I.split == sp]; ds = dsum(T, DL[sp])
    out.setdefault("split_extra", {})[sp] = dict(
        top5_day_share=round(float(ds.nlargest(5).sum()) / float(ds.sum()), 2) if ds.sum() > 0 else None,
        ex_top5_days=round(float(ds.sum() - ds.nlargest(5).sum()), 1),
        median_traded_day=round(float(ds[ds.index.isin(T.day.unique())].median()), 2),
        by_tag={g: dict(n=int(len(x)), ret_sum=round(float(x.ret.sum()), 1), day_sum=round(float(dsum(x, DL[sp]).sum()), 1)) for g, x in T.groupby("tag")},
        by_side={g: dict(n=int(len(x)), ret_sum=round(float(x.ret.sum()), 1)) for g, x in T.groupby("side")},
        by_month={m: round(float(v), 1) for m, v in ds.groupby(ds.index.str[:7]).sum().items()},
        price_modes=T.price.value_counts().to_dict())
json.dump(out, open(os.path.join(HERE, "v2_summary.json"), "w"), indent=1, default=str)
print(json.dumps({k: v for k, v in out.items() if k not in ("null_time", "null_side")}, indent=1, default=str))
for kind in ("null_time", "null_side"):
    for sp in SPL:
        r = out[kind][sp]
        print(kind, sp, {k: v for k, v in r.items() if k != "seeds"})
        for s in r["seeds"]:
            print("   ", s["seed"], s.get("trades"), s.get("per_trade"), s.get("day_sum"), s.get("pooled_gain"))
