"""score verify_tp20.py outputs: delay, null, concentration, by tag; through arena.stats on evaluate's own day lists."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

SEEDS = [7, 19, 31, 43, 59]
SPL = ("found", "judged", "window")


def dd_list(sp, typ):
    days = arena.sessions(sp)
    return [d for d in days if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry") and (typ == "normal" or arena.has_wx(d))
            and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


DL = {(sp, typ): dd_list(sp, typ) for sp in SPL for typ in ("normal", "expiry")}
for sp in SPL:
    DL[(sp, "all")] = sorted(set(DL[(sp, "normal")]) | set(DL[(sp, "expiry")]))

KEEP = ("sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t")


def st(T, sp, typ):
    s = arena.stats(T, DL[(sp, typ)])
    return {k: s.get(k) for k in KEEP}


load = lambda k: pd.read_parquet(os.path.join(HERE, f"tp20_T_{k}.parquet"))
B = load("base")
out = {"base": {}, "lag30": {}, "lag120": {}}
for k in out:
    T = B if k == "base" else load(k)
    for sp in SPL:
        for typ in ("normal", "expiry", "all"):
            out[k][f"{sp}/{typ}"] = st(T, sp, typ)

for mode in ("tag", "all"):
    res = {}
    Ts = {s: load(f"null_{mode}_{s}") for s in SEEDS}
    for sp in SPL:
        for typ in ("normal", "expiry", "all"):
            rows = [st(Ts[s], sp, typ) for s in SEEDS]
            pt = np.array([r["per_trade"] for r in rows], float); ds = np.array([r["day_sum"] for r in rows], float)
            b = out["base"][f"{sp}/{typ}"]
            res[f"{sp}/{typ}"] = dict(trades=[r["trades"] for r in rows], per_trade=pt.tolist(), day_sum=ds.tolist(),
                                       pt_mean=round(pt.mean(), 2), pt_sd=round(pt.std(ddof=1), 2), ds_mean=round(ds.mean(), 1),
                                       ds_sd=round(ds.std(ddof=1), 1), idea_trades=b["trades"], idea_pt=b["per_trade"], idea_ds=b["day_sum"],
                                       pt_gap_sd=round((b["per_trade"] - pt.mean()) / pt.std(ddof=1), 2),
                                       ds_gap_sd=round((b["day_sum"] - ds.mean()) / ds.std(ddof=1), 2),
                                       beats_all_seeds=bool(b["per_trade"] > pt.max() and b["day_sum"] > ds.max()))
    out[f"null_{mode}"] = res


def daysum(T, days):
    T = T[T.day.isin(days)]
    dd = T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1))
    return float(dd.sum())


FJ = B[B.split.isin(["found", "judged"])]
days_fj = DL[("found", "all")] + DL[("judged", "all")]
tot = daysum(FJ, days_fj)
top = FJ.sort_values("ret", ascending=False).head(5)
wo = daysum(FJ.drop(top.index), days_fj)
FJn = FJ[FJ.day.isin(DL[("found", "normal")] + DL[("judged", "normal")])]
totn = daysum(FJn, DL[("found", "normal")] + DL[("judged", "normal")])
topn = FJn.sort_values("ret", ascending=False).head(5)
won = daysum(FJn.drop(topn.index), DL[("found", "normal")] + DL[("judged", "normal")])
out["concentration"] = dict(total_day_sum=round(tot, 1), without_top5=round(wo, 1), top5_share_pct=round(100 * (tot - wo) / tot, 1),
                            top5_rets=top.ret.round(1).tolist(), top5_days=top.day.tolist(), top5_tags=top.tag.tolist(),
                            sum_top5_ret_pct_of_total=round(100 * top.ret.sum() / tot, 1),
                            normal_total=round(totn, 1), normal_without_top5=round(won, 1),
                            normal_top5_share_pct=round(100 * (totn - won) / totn, 1), normal_top5_rets=topn.ret.round(1).tolist())
bt = {}
for (sp, ex, tag), g in B.assign(ex=np.where(B.dte == 0, "expiry", "normal")).groupby(["split", "ex", "tag"]):
    bt[f"{sp}/{ex}/{tag}"] = dict(n=len(g), mean=round(g.ret.mean(), 2), win=round(100 * (g.ret > 0).mean(), 1))
out["by_tag"] = bt
out["why"] = {sp: g.why.value_counts().to_dict() for sp, g in B.groupby("split")}
nf = pd.read_csv(os.path.join(HERE, "tp20_nullfit.csv"))
out["nullfit"] = dict(rows=len(nf), exact=int((nf.k == nf.got).sum()), short=int((nf.got < nf.k).sum()), mean_tries=round(nf.tries.mean(), 1))
json.dump(out, open(os.path.join(HERE, "tp20_verdict.json"), "w"), indent=1)
for k in ("base", "lag30", "lag120"):
    print(k)
    for kk, v in out[k].items():
        print("  ", kk, v)
for m in ("null_tag", "null_all"):
    print(m)
    for kk, v in out[m].items():
        print("  ", kk, {x: v[x] for x in ("trades", "pt_mean", "pt_sd", "ds_mean", "ds_sd", "idea_trades", "idea_pt", "idea_ds", "pt_gap_sd", "ds_gap_sd", "beats_all_seeds")})
print("concentration", out["concentration"])
print("nullfit", out["nullfit"])
for kk, v in bt.items():
    print("  ", kk, v)
print("why", out["why"])
