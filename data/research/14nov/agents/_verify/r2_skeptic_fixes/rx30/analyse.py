import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s
HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = [11, 23, 37, 41, 59]
K = ["trades", "per_day", "winners", "per_trade", "day_sum", "t", "pooled_gain"]
out = {}


def row(R, sp, typ="normal"):
    r = R[(R.split == sp) & (R.days == typ)]
    return {k: (None if k not in r or pd.isna(r.iloc[0][k]) else float(r.iloc[0][k])) for k in K} if len(r) else {}


Rb = pd.read_csv(os.path.join(HERE, "R_base.csv"))
print(Rb[["split", "days", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "champ_day_sum", "pooled_day_sum", "pooled_gain"]].to_string(index=False))
for sp in ("found", "judged", "window"):
    out[sp] = {"base": row(Rb, sp), "expiry_trades": row(Rb, sp, "expiry").get("trades")}
for d in (30, 120):
    Rd = pd.read_csv(os.path.join(HERE, f"R_d{d}.csv"))
    for sp in ("found", "judged", "window"):
        out[sp][f"d{d}"] = row(Rd, sp)
TB = pd.read_parquet(os.path.join(HERE, "trades_base.parquet"))
for sp in ("found", "judged"):
    ns = []
    for s in SEEDS:
        Rn = pd.read_csv(os.path.join(HERE, f"R_null{s}.csv"))
        Tn = pd.read_parquet(os.path.join(HERE, f"trades_null{s}.parquet"))
        r = row(Rn, sp); r["ce"] = float((Tn[Tn.split == sp].side == "CE").mean())
        ns.append(r)
    pt = np.array([x["per_trade"] for x in ns]); ds = np.array([x["day_sum"] for x in ns]); nt = np.array([x["trades"] for x in ns])
    bt = TB[TB.split == sp]
    se = bt.ret.std(ddof=1) / np.sqrt(len(bt))
    out[sp]["null"] = dict(per_trade=list(pt), day_sum=list(ds), trades=list(nt), per_trade_mean=round(pt.mean(), 2), per_trade_sd=round(pt.std(ddof=1), 2),
                           day_sum_mean=round(ds.mean(), 1), day_sum_sd=round(ds.std(ddof=1), 1), trades_mean=round(nt.mean(), 1),
                           ce_share=round(float(np.mean([x["ce"] for x in ns])), 3))
    out[sp]["idea_ce_share"] = round(float((bt.side == "CE").mean()), 3)
    out[sp]["idea_per_trade_se"] = round(float(se), 2)
    out[sp]["z_per_trade_vs_null"] = round(float((bt.ret.mean() - pt.mean()) / se), 2)
    out[sp]["why"] = bt.why.value_counts().to_dict()
# concentration over found + judged
FJ = TB[TB.split.isin(["found", "judged"])]
tot = out["found"]["base"]["day_sum"] + out["judged"]["base"]["day_sum"]
top = FJ.sort_values("ret", ascending=False).head(5)
out["concentration"] = dict(total_day_sum=tot, top5_ret_sum=round(float(top.ret.sum()), 1), top5_share_pct=round(100 * float(top.ret.sum()) / tot, 1) if tot else None,
                            top5=top[["day", "i_in", "side", "ret", "why", "split"]].to_dict("records"))
DD = {sp: [d for d in arena.sessions(sp) if d in lab1s.meta() and not arena.is_expiry(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))] for sp in ("found", "judged")}
rest = FJ.drop(top.index)
ex = sum(arena.stats(rest[rest.split == sp], DD[sp]).get("day_sum", 0) for sp in ("found", "judged"))
out["concentration"]["day_sum_without_top5"] = round(float(ex), 1)
out["concentration"]["share_by_removal_pct"] = round(100 * (tot - ex) / tot, 1) if tot else None
# old found trades vs mine
old = pd.read_parquet(r"D:\ApexOptions\data\research\14nov\agents\reentry\trades_rx30_found.parquet")
mf = TB[TB.split == "found"]
out["found_vs_round1"] = dict(round1_trades=len(old), round1_per_trade=round(float(old.ret.mean()), 2), mine_trades=len(mf),
                              same_entries=int(len(set(zip(old.day, old.i_in)) & set(zip(mf.day, mf.i_in)))),
                              price_modes=mf.price.value_counts().to_dict(), round1_price=old.price.value_counts().to_dict() if "price" in old else None)
print(json.dumps(out, indent=1, default=str))
json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=1, default=str)
