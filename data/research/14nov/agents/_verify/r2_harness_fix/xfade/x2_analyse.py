"""Summaries for the xfade skeptic check: nulls (mean / sd / max over seeds), delay, flip, causal-IV, concentration,
time-of-day split. Reads only this folder's outputs and the champion cache. Normal days only (the idea never trades
expiry days)."""
import os, sys, json
sys.path.insert(0, r"D:\ApexOptions"); sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = [11, 23, 37, 41, 53]
RR = pd.read_csv(os.path.join(HERE, "res_all.csv"))
RR = RR[RR.days == "normal"]
K = ["trades", "per_day", "winners", "per_trade", "day_sum", "t", "pooled_gain"]


def row(name, sp):
    r = RR[(RR.idea == name) & (RR.split == sp)]
    return {k: (None if pd.isna(r.iloc[0][k]) else float(r.iloc[0][k])) for k in K if k in r} if len(r) else None


out = {}
for sp in ("found", "judged", "window"):
    o = {"idea": row("idea", sp)}
    for k in ("d30", "d120", "flip", "zoh_idea"):
        o[k] = row(k, sp)
    for fam in ("nullA", "nullAseq", "zoh_nullA", "nullB", "nullT"):
        rs = [row(f"{fam}_{s}", sp) for s in SEEDS]
        rs = [r for r in rs if r]
        if not rs:
            continue
        pt = np.array([r["per_trade"] if r["per_trade"] is not None else np.nan for r in rs])
        ds = np.array([r["day_sum"] for r in rs]); pg = np.array([r["pooled_gain"] for r in rs])
        o[fam] = dict(per_trade_mean=round(float(np.nanmean(pt)), 2), per_trade_sd=round(float(np.nanstd(pt, ddof=1)), 2),
                      per_trade_max=round(float(np.nanmax(pt)), 2), day_sum_mean=round(float(ds.mean()), 1),
                      day_sum_sd=round(float(ds.std(ddof=1)), 1), day_sum_max=round(float(ds.max()), 1),
                      trades_mean=round(float(np.mean([r["trades"] for r in rs])), 1), pooled_gain_mean=round(float(pg.mean()), 1),
                      per_seed_day_sum=[round(float(x), 1) for x in ds], per_seed_per_trade=[round(float(x), 2) for x in pt])
        if o["idea"]:
            o[fam]["z_per_trade"] = round((o["idea"]["per_trade"] - o[fam]["per_trade_mean"]) / max(o[fam]["per_trade_sd"], 1e-9), 2)
            o[fam]["z_day_sum"] = round((o["idea"]["day_sum"] - o[fam]["day_sum_mean"]) / max(o[fam]["day_sum_sd"], 1e-9), 1)
    out[sp] = o

# concentration: share of the idea's found + judged day_sum from its 5 best trades (exact under daily compounding)
TI = pd.read_parquet(os.path.join(HERE, "tr_idea.parquet"))
TI = TI[TI.split.isin(["found", "judged"])].copy()
def daysum(T):
    return float(T.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).sum())
tot = daysum(TI)
top = TI.nlargest(5, "ret")
rest = TI.drop(top.index)
out["concentration"] = dict(total_day_sum_found_judged=round(tot, 1), without_top5=round(daysum(rest), 1),
                            top5_share_pct=round(100 * (tot - daysum(rest)) / tot, 1) if tot else None,
                            top5_ret_sum_share_pct=round(100 * top.ret.sum() / tot, 1) if tot else None,
                            top5=top[["day", "i_in", "side", "tag", "ret", "why", "split"]].to_dict("records"),
                            top10_share_pct=round(100 * (tot - daysum(TI.drop(TI.nlargest(10, "ret").index))) / tot, 1) if tot else None)

# time-of-day: idea vs null A and null T per hour bucket (found + judged pooled), per-trade mean
def hour_tab(T):
    T = T[T.split.isin(["found", "judged"])]
    return T.assign(h=(T.i_in // 3600)).groupby("h").ret.agg(["count", "mean"]).round(2)
tabs = {"idea": hour_tab(TI)}
for fam in ("nullA", "nullT", "flip"):
    fs = [os.path.join(HERE, f"tr_{fam}_{s}.parquet") for s in SEEDS] if fam != "flip" else [os.path.join(HERE, "tr_flip.parquet")]
    T = pd.concat([pd.read_parquet(f) for f in fs if os.path.exists(f)], ignore_index=True)
    tabs[fam] = hour_tab(T)
tod = pd.concat(tabs, axis=1)
print(tod.to_string())
out["tod"] = {k: {str(h): [int(v["count"]), float(v["mean"])] for h, v in t.iterrows()} for k, t in tabs.items()}

# per tag (box size), idea, found and judged
TI2 = pd.read_parquet(os.path.join(HERE, "tr_idea.parquet"))
print(TI2.groupby(["split", "tag"]).ret.agg(["count", "mean"]).round(2).to_string())
print(TI2.groupby(["split", "side"]).ret.agg(["count", "mean"]).round(2).to_string())
print(TI2.groupby(["split", "why"]).ret.agg(["count", "mean"]).round(2).to_string())
json.dump(out, open(os.path.join(HERE, "x2_summary.json"), "w"), indent=1, default=str)
print(json.dumps({sp: {k: v for k, v in out[sp].items()} for sp in ("found", "judged", "window")}, indent=1, default=str))
print(json.dumps(out["concentration"], indent=1, default=str))
