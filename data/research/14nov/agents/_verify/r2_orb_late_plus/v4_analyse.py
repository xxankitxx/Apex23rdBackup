"""Reads v3_* outputs (gen_orbl_rev45 skeptic pass): idea rows, delays, random-time null, coin-side null,
concentration, by tag / side / exit / month, per split and day type.   py -3.13 v4_analyse.py"""
import os, sys, json
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = [11, 23, 37, 41, 53]
SPL = ("found", "judged", "window")
TYP = ("normal", "expiry", "both")
C = arena.champion_trades()


def dlist(sp, typ):
    out = []
    for d in arena.sessions(sp):
        if d not in lab1s.meta() or not (d in arena.REC or os.path.exists(arena._fut_path(d))):
            continue
        e = arena.is_expiry(d)
        if typ == "normal" and e:
            continue
        if typ == "expiry" and (not e or not arena.has_wx(d)):
            continue
        if typ == "both" and e and not arena.has_wx(d):
            continue
        out.append(d)
    return out


DL = {(sp, ty): dlist(sp, ty) for sp in SPL for ty in TYP}


def st(T, sp, ty):
    dd = DL[(sp, ty)]
    Tt = T[T.day.isin(dd)] if len(T) else T
    s = arena.stats(Tt, dd)
    Ct = C[C.day.isin(dd)]
    both = arena.pool(Ct, Tt) if len(Tt) else Ct
    s["pooled_gain"] = round(arena.stats(both, dd).get("day_sum", 0) - arena.stats(Ct, dd).get("day_sum", 0), 1)
    return s


def dsum(T, dd):
    if not len(T):
        return pd.Series(0.0, index=dd)
    return T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(dd).fillna(0.0)


def rd(p):
    return pd.read_parquet(p) if os.path.exists(p) else pd.DataFrame()


out = {}
I = rd(os.path.join(HERE, "v3_idea_trades.parquet"))
Dd = rd(os.path.join(HERE, "v3_idea_direct.parquet"))
k1 = sorted(zip(I.day, I.i_in, I.side, I.ret.round(6))); k2 = sorted(zip(Dd.day, Dd.i_in, Dd.side, Dd.ret.round(6)))
out["direct_equals_evaluate"] = k1 == k2
out["idea"] = {f"{sp}/{ty}": st(I[I.split == sp], sp, ty) for sp in SPL for ty in TYP}
for dname in ("d30", "d120"):
    T = rd(os.path.join(HERE, f"v3_{dname}.parquet"))
    out[dname] = {f"{sp}/{ty}": st(T[T.split == sp], sp, ty) for sp in SPL for ty in TYP}
for kind in ("null_time", "null_side"):
    res = {}
    for sp in SPL:
        for ty in TYP:
            rows = []
            for s in SEEDS:
                T = rd(os.path.join(HERE, f"v3_{kind}_{s}.parquet"))
                T = T[T.split == sp] if len(T) else T
                r = st(T, sp, ty); r["seed"] = s
                rows.append(r)
            R = pd.DataFrame(rows)
            res[f"{sp}/{ty}"] = dict(seeds=R[["seed", "trades", "per_trade", "day_sum", "pooled_gain"]].to_dict(orient="records"),
                                     trades_mean=round(float(R.trades.mean()), 1),
                                     per_trade_mean=round(float(R.per_trade.mean()), 2), per_trade_sd=round(float(R.per_trade.std(ddof=1)), 2),
                                     day_sum_mean=round(float(R.day_sum.mean()), 1), day_sum_sd=round(float(R.day_sum.std(ddof=1)), 1),
                                     day_sum_max=round(float(R.day_sum.max()), 1), pooled_gain_mean=round(float(R.pooled_gain.mean()), 1))
    out[kind] = res
# concentration: share of (found + judged) idea day_sum from its 5 best trades and 5 best days, by day type
conc = {}
for ty in TYP:
    FJ = pd.concat([I[(I.split == sp) & I.day.isin(DL[(sp, ty)])] for sp in ("found", "judged")])
    tot = out["idea"][f"found/{ty}"].get("day_sum", 0) + out["idea"][f"judged/{ty}"].get("day_sum", 0)
    top5 = FJ.nlargest(5, "ret")
    dsa = pd.concat([dsum(FJ[FJ.split == sp], DL[(sp, ty)]) for sp in ("found", "judged")])
    conc[ty] = dict(fj_day_sum=round(tot, 1), top5_ret_sum=round(float(top5.ret.sum()), 1),
                    top5_trade_share_pct=round(100 * float(top5.ret.sum()) / tot, 1) if tot else None,
                    fj_ex_top5_trades=round(tot - float(top5.ret.sum()), 1),
                    top5_day_share_pct=round(100 * float(dsa.nlargest(5).sum()) / float(dsa.sum()), 1) if dsa.sum() else None,
                    fj_ex_top5_days=round(float(dsa.sum() - dsa.nlargest(5).sum()), 1),
                    top5_trades=top5[["day", "split", "tag", "side", "why", "ret"]].to_dict(orient="records"))
out["concentration"] = conc
for sp in SPL:
    for ty in ("normal", "expiry"):
        dd = DL[(sp, ty)]
        T = I[(I.split == sp) & I.day.isin(dd)]; ds = dsum(T, dd)
        if not len(T):
            continue
        out.setdefault("split_extra", {})[f"{sp}/{ty}"] = dict(
            top5_day_share=round(float(ds.nlargest(5).sum()) / float(ds.sum()), 2) if ds.sum() > 0 else None,
            ex_top5_days=round(float(ds.sum() - ds.nlargest(5).sum()), 1),
            median_traded_day=round(float(ds[ds.index.isin(T.day.unique())].median()), 2),
            by_tag={g: dict(n=int(len(x)), ret_sum=round(float(x.ret.sum()), 1), mean=round(float(x.ret.mean()), 2)) for g, x in T.groupby("tag")},
            by_side={g: dict(n=int(len(x)), ret_sum=round(float(x.ret.sum()), 1), mean=round(float(x.ret.mean()), 2)) for g, x in T.groupby("side")},
            by_why={g: dict(n=int(len(x)), mean=round(float(x.ret.mean()), 2)) for g, x in T.groupby("why")},
            by_month={m: round(float(v), 1) for m, v in ds.groupby(ds.index.str[:7]).sum().items()},
            price_modes=T.price.value_counts().to_dict())
json.dump(out, open(os.path.join(HERE, "v4_summary.json"), "w"), indent=1, default=str)
print("direct_equals_evaluate", out["direct_equals_evaluate"])
for blk in ("idea", "d30", "d120"):
    for k, v in out[blk].items():
        print(f"{blk:5s} {k:14s}", {x: v.get(x) for x in ("trades", "per_trade", "winners", "day_sum", "t", "days_up", "pooled_gain")})
for kind in ("null_time", "null_side"):
    for k, r in out[kind].items():
        print(kind, k, {x: y for x, y in r.items() if x != "seeds"})
        print("     ", [(s["seed"], s.get("trades"), s.get("per_trade"), s.get("day_sum")) for s in r["seeds"]])
print(json.dumps(out["concentration"], indent=1, default=str))
print(json.dumps(out.get("split_extra"), indent=1, default=str))
