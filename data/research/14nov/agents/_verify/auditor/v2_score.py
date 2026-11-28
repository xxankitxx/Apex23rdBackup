"""score the v1 pass with arena.stats / arena.pool on evaluate's own day lists."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import sys, json
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work"); sys.path.insert(0, r"D:\ApexOptions")
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import arena, lab1s

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = [11, 23, 37, 41, 53] + [101 + 7 * k for k in range(15)]
PRIMARY = SEEDS[:5]
C = arena.champion_trades()


def daylist(sp, typ):
    return [d for d in arena.sessions(sp) if d in lab1s.meta() and arena.is_expiry(d) == (typ == "expiry")
            and (typ == "normal" or arena.has_wx(d)) and (d in arena.REC or os.path.exists(arena._fut_path(d)))]


def load(k):
    p = os.path.join(HERE, f"v1_tr_{k}.parquet")
    return pd.read_parquet(p) if os.path.exists(p) else pd.DataFrame()


rows = []
runs = ["idea", "d30", "d120", "flip"] + [f"n{s}" for s in SEEDS]
TT = {k: load(k) for k in runs}
for k in runs:
    T = TT[k]
    for sp in ("found", "judged", "window"):
        for typ in ("normal", "expiry"):
            dd = daylist(sp, typ)
            Tt = T[T.day.isin(dd)] if len(T) else T
            r = dict(run=k, split=sp, days=typ, **arena.stats(Tt, dd))
            Ct = C[C.day.isin(dd)]
            both = arena.pool(Ct, Tt) if len(Tt) else Ct
            sc, sb = arena.stats(Ct, dd), arena.stats(both, dd)
            r.update(pooled_gain=round(sb.get("day_sum", 0) - sc.get("day_sum", 0), 1))
            rows.append(r)
R = pd.DataFrame(rows)
R.to_csv(os.path.join(HERE, "v2_res.csv"), index=False)
cols = ["run", "split", "days", "sessions", "trades", "per_day", "winners", "per_trade", "day_sum", "t", "pooled_gain"]
with pd.option_context("display.width", 250, "display.max_rows", 500):
    print(R[R.run.isin(["idea", "d30", "d120", "flip"])][cols].to_string(index=False))
    # null summaries
    N = R[R.run.str.startswith("n")].copy()
    N["primary"] = N.run.isin([f"n{s}" for s in PRIMARY])
    for grp, sub in (("primary5", N[N.primary]), ("all20", N)):
        g = sub.groupby(["split", "days"]).agg(trades=("trades", "mean"), per_trade=("per_trade", "mean"), pt_sd=("per_trade", "std"),
                                                 day_sum=("day_sum", "mean"), ds_sd=("day_sum", "std"), ds_max=("day_sum", "max"))
        print("\nNULL", grp); print(g.round(2).to_string())
    I = R[R.run == "idea"].set_index(["split", "days"])
    print("\nidea rank among 20 null seeds (day_sum): share of nulls >= idea")
    for (sp, typ), r in I.iterrows():
        nn = N[(N.split == sp) & (N.days == typ)]
        print(sp, typ, "idea", r.day_sum, "p_ds", round((nn.day_sum >= r.day_sum).mean(), 2), "p_pt", round((nn.per_trade >= r.per_trade).mean(), 2))
# trade-level null: per-trade distribution, per-day matched difference
idea = TT["idea"]
print("\nside mix idea:", idea.groupby(["split", "typ"]).side.value_counts().unstack().to_string())
# concentration: found + judged, both day types and normal only
for lab, sel in (("both types", idea.split.isin(["found", "judged"])), ("normal only", idea.split.isin(["found", "judged"]) & (idea.typ == "normal")),
                 ("expiry only", idea.split.isin(["found", "judged"]) & (idea.typ == "expiry"))):
    x = idea[sel]
    tot_dsum = 0.0
    for sp in ("found", "judged"):
        for typ in (("normal", "expiry") if lab == "both types" else ((lab.split()[0],))):
            dd = daylist(sp, typ)
            tot_dsum += arena.stats(x[x.day.isin(dd)], dd).get("day_sum", 0)
    top5 = x.ret.nlargest(5)
    print(f"\nconcentration [{lab}]: trades {len(x)} total day_sum {tot_dsum:.1f} top5 sum {top5.sum():.1f} share {100 * top5.sum() / tot_dsum:.0f}% "
          f"top5 {list(top5.round(1))} days {list(x.loc[top5.index, 'day'])}; day_sum without top5 {tot_dsum - top5.sum():.1f}")
# delay: per-trade sign
for k in ("d30", "d120"):
    m = idea.merge(TT[k][["day", "ret"]], on="day", suffixes=("", "_" + k))
    print(k, "matched days", len(m), "mean idea", round(m.ret.mean(), 2), "mean delayed", round(m["ret_" + k].mean(), 2))
# entry minute profile
idea["min"] = (idea.i_in // 60)
print("\nentry minute quantiles", idea.groupby("typ")["min"].describe().round(0).to_string())
print("exit reasons", idea.groupby(["typ", "why"]).size().to_string())
