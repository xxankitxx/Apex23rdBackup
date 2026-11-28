"""score the verify.py trades: evaluate-equivalent rows, delay, random null, concentration -> verdict.json"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

SEEDS = [101, 202, 303, 404, 505]
SPL = ("found", "judged", "window")
TYPES = ("normal", "expiry", "all")
C = arena.champion_trades()                     # cached parquet (never rebuilt here)
L = lambda k: pd.read_parquet(os.path.join(HERE, f"T_{k}.parquet"))


def dd_days(sp, typ):
    days = arena.sessions(sp)
    f = lambda d, t: (d in lab1s.meta() and arena.is_expiry(d) == (t == "expiry") and (t == "normal" or arena.has_wx(d))
                      and (d in arena.REC or os.path.exists(arena._fut_path(d))))
    if typ == "all":
        return [d for d in days if f(d, "normal") or f(d, "expiry")]
    return [d for d in days if f(d, typ)]


DD = {(sp, ty): dd_days(sp, ty) for sp in SPL for ty in TYPES}


def row(T, sp, ty, pooled=False):
    dd = DD[(sp, ty)]
    Tt = T[(T.split == sp) & T.day.isin(dd)] if len(T) else T
    s = arena.stats(Tt, dd)
    r = {k: s.get(k) for k in ("sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t")}
    if pooled and ty != "all":
        Ct = C[C.day.isin(dd)]
        both = arena.pool(Ct, Tt) if len(Tt) else Ct
        sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
        r["champ_day_sum"] = sc.get("day_sum", 0); r["pooled_day_sum"] = sb.get("day_sum", 0)
        r["pooled_gain"] = round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1)
    return r


B = L("base")
res = {"base": {f"{sp}/{ty}": row(B, sp, ty, pooled=True) for sp in SPL for ty in TYPES}}
for lag in (30, 120):
    T = L(f"lag{lag}")
    res[f"lag{lag}"] = {f"{sp}/{ty}": row(T, sp, ty) for sp in SPL for ty in TYPES}
for mode in ("tag", "all"):
    nl = {}
    for sp in SPL:
        for ty in TYPES:
            rs = [row(L(f"null_{mode}_{s}"), sp, ty) for s in SEEDS]
            pt = np.array([r["per_trade"] if r["trades"] else np.nan for r in rs], float)
            ds = np.array([r["day_sum"] if r["trades"] else np.nan for r in rs], float)
            b = res["base"][f"{sp}/{ty}"]
            nl[f"{sp}/{ty}"] = dict(trades=[r["trades"] for r in rs], per_trade=pt.round(2).tolist(), day_sum=ds.round(1).tolist(),
                                    pt_mean=round(np.nanmean(pt), 2), pt_sd=round(np.nanstd(pt, ddof=1), 2),
                                    ds_mean=round(np.nanmean(ds), 1), ds_sd=round(np.nanstd(ds, ddof=1), 1),
                                    idea_pt=b["per_trade"], idea_ds=b["day_sum"],
                                    pt_gap_sd=round((b["per_trade"] - np.nanmean(pt)) / np.nanstd(pt, ddof=1), 2),
                                    ds_gap_sd=round((b["day_sum"] - np.nanmean(ds)) / np.nanstd(ds, ddof=1), 2),
                                    beats_all_seeds=bool(b["per_trade"] > np.nanmax(pt) and b["day_sum"] > np.nanmax(ds)))
    res[f"null_{mode}"] = nl


def daysum(T, days):
    return arena.stats(T, days).get("day_sum", 0.0)


# concentration: found + judged, both day types
FJ = B[B.split.isin(["found", "judged"])]
days = DD[("found", "all")] + DD[("judged", "all")]
tot = daysum(FJ, days)
top = FJ.sort_values("ret", ascending=False).head(5)
wo = daysum(FJ.drop(top.index), days)
FJn = FJ[FJ.dte != 0]; dn = DD[("found", "normal")] + DD[("judged", "normal")]
totn = daysum(FJn, dn); topn = FJn.sort_values("ret", ascending=False).head(5)
won = daysum(FJn.drop(topn.index), dn)
res["concentration"] = dict(total_day_sum=round(tot, 1), without_top5=round(wo, 1), top5_share_pct=round(100 * (tot - wo) / tot, 1),
                            top5_rets=top.ret.round(1).tolist(), top5_days=top.day.tolist(), top5_tags=top.tag.tolist(),
                            sum_top5_ret_pct_of_total=round(100 * top.ret.sum() / tot, 1),
                            normal_total=round(totn, 1), normal_without_top5=round(won, 1),
                            normal_top5_share_pct=round(100 * (totn - won) / totn, 1))
# per-tag split on normal days (base)
res["by_tag"] = {f"{sp}/{ty}/{tg}": dict(n=int(len(g)), mean=round(g.ret.mean(), 2), win=round(100 * (g.ret > 0).mean(), 1))
                 for (sp, ty, tg), g in B.assign(ty=np.where(B.dte == 0, "expiry", "normal")).groupby(["split", "ty", "tag"])}
res["why"] = B.groupby(["split"]).why.value_counts().unstack(fill_value=0).to_dict(orient="index")
json.dump(res, open(os.path.join(HERE, "verdict.json"), "w"), indent=1, default=float)
print(json.dumps(res, indent=1, default=float))
