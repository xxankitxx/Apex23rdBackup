"""post-process verify_trades.pkl: base vs delays vs random nulls, concentration."""
import sys, os, pickle, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd
import arena, lab1s

OUT = r"D:\ApexOptions\data\research\14nov\agents\_verify\squeeze"
P = pickle.load(open(os.path.join(OUT, "verify_trades.pkl"), "rb"))
SEEDS = [11, 23, 37, 51, 73]


def dd_normal(sp):
    days = arena.sessions(sp)
    return [d for d in days if d in lab1s.meta() and not arena.is_expiry(d) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


DD = {sp: dd_normal(sp) for sp in ("found", "judged", "window")}
KEEP = ("trades", "per_day", "winners", "per_trade", "day_sum", "t", "worst_day", "best_day")


def st(rows, sp):
    T = pd.DataFrame(rows)
    s = arena.stats(T, DD[sp])
    return {k: s.get(k) for k in KEEP}


res = {"base": {}, "delay": {}, "nullU": {}, "nullT": {}}
for sp in ("found", "judged", "window"):
    res["base"][sp] = st(P["BASE"], sp)
    for k in ("d30", "d120"):
        res["delay"].setdefault(k, {})[sp] = st(P["VAR"][k], sp)
    for kind, pre in (("nullU", "nu"), ("nullT", "nt")):
        per = [st(P["VAR"][f"{pre}{s}"], sp) for s in SEEDS]
        a = lambda f: [p[f] for p in per]
        res[kind][sp] = dict(per_seed_per_trade=a("per_trade"), per_seed_day_sum=a("day_sum"), per_seed_trades=a("trades"),
                             per_seed_winners=a("winners"),
                             mean_per_trade=round(float(np.mean(a("per_trade"))), 3), sd_per_trade=round(float(np.std(a("per_trade"), ddof=1)), 3),
                             mean_day_sum=round(float(np.mean(a("day_sum"))), 1), sd_day_sum=round(float(np.std(a("day_sum"), ddof=1)), 1),
                             mean_winners=round(float(np.mean(a("winners"))), 1))

# per-trade z of the idea vs the null distribution of trade returns (pooled seeds), Welch-style
for kind, pre in (("nullU", "nu"), ("nullT", "nt")):
    for sp in ("found", "judged"):
        B = pd.DataFrame(P["BASE"]); B = B[B.day.isin(DD[sp])].ret.to_numpy()
        Nl = pd.concat([pd.DataFrame(P["VAR"][f"{pre}{s}"]) for s in SEEDS]); Nl = Nl[Nl.day.isin(DD[sp])].ret.to_numpy()
        z = (B.mean() - Nl.mean()) / np.sqrt(B.var(ddof=1) / len(B) + Nl.var(ddof=1) / len(Nl))
        res[kind][sp]["welch_z_per_trade"] = round(float(z), 2)

# concentration: share of found + judged day_sum that disappears without the idea's 5 best trades
B = pd.DataFrame(P["BASE"])
B_fj = B[B.day.isin(DD["found"] + DD["judged"])].copy()
tot = st(B_fj.to_dict("records"), "found")["day_sum"] + st(B_fj.to_dict("records"), "judged")["day_sum"]
top = B_fj.sort_values("ret", ascending=False).head(5)
rest = B_fj.drop(top.index)
tot_wo = st(rest.to_dict("records"), "found")["day_sum"] + st(rest.to_dict("records"), "judged")["day_sum"]
conc = dict(total_day_sum=round(tot, 1), without_top5=round(tot_wo, 1), share_pct=round(100 * (tot - tot_wo) / tot, 1) if tot else None,
            top5_ret_sum=round(float(top.ret.sum()), 1), top5=top[["day", "i_in", "side", "ret", "why", "tag"]].to_dict("records"))
res["concentration"] = conc

# by tag (box length) and side, found and judged
B["split"] = B.day.map(lambda d: "found" if d in DD["found"] else ("judged" if d in DD["judged"] else ("window" if d in DD["window"] else "?")))
by = B.groupby(["split", "tag"]).ret.agg(["count", "mean"]).round(2)
by2 = B.groupby(["split", "side"]).ret.agg(["count", "mean"]).round(2)
B["hour"] = (B.i_in // 3600)
by3 = B.groupby(["split", "hour"]).ret.agg(["count", "mean"]).round(2)

print(json.dumps(res, indent=1, default=str))
print(by.to_string()); print(by2.to_string()); print(by3.to_string())
json.dump(res, open(os.path.join(OUT, "verdict_numbers.json"), "w"), indent=1, default=str)
