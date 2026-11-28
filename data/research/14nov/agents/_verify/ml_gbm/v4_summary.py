"""summary of the skeptic checks (v3 run, one data snapshot): null means, paired per-day differences, concentration."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"D:\ApexOptions\data\research\14nov\work")
import numpy as np, pandas as pd

R = pd.read_csv(os.path.join(HERE, "v3_null.csv"))
T = pd.read_parquet(os.path.join(HERE, "v3_null_trades.parquet"))
meta = json.load(open(os.path.join(HERE, "v3_null_meta.json")))
print("shortfall", {k: sum(v.values()) for k, v in meta["shortfall"].items()})


def dayres(df, days):
    if not len(df):
        return pd.Series(0.0, index=days)
    return df.groupby("day").ret.apply(lambda r: 100 * (np.prod(1 + r.to_numpy() / 100) - 1)).reindex(days).fillna(0.0)


out = {}
for sp in ("found", "judged"):
    r = R[R.split == sp].set_index("variant")
    days = sorted(set(T[T.split == sp].day))
    # all normal sessions of the split (stats in R are over these; use idea+null trades' union plus zero days)
    n_sess = int(r.loc["idea", "sessions"])
    idea = r.loc["idea"]
    print(f"\n== {sp}: idea trades {idea.trades} per_trade {idea.per_trade} day_sum {idea.day_sum} t {idea.t}")
    for nm in ("span", "tod"):
        rows = r.loc[[v for v in r.index if v.startswith(f"null_{nm}_")]]
        print(f"  null {nm}: trades {rows.trades.tolist()} per_trade mean {rows.per_trade.mean():+.2f} sd {rows.per_trade.std():.2f} "
              f"[{rows.per_trade.min():+.2f}, {rows.per_trade.max():+.2f}]  day_sum mean {rows.day_sum.mean():+.1f} sd {rows.day_sum.std():.1f} "
              f"[{rows.day_sum.min():+.1f}, {rows.day_sum.max():+.1f}]  winners {rows.winners.mean():.1f}")
        # paired per day: idea day result minus the mean null day result over seeds
        Ts = T[T.split == sp]
        alld = sorted(set(Ts.day))
        di = dayres(Ts[Ts.variant == "idea"], alld)
        dn = pd.concat([dayres(Ts[Ts.variant == v], alld) for v in rows.index], axis=1).mean(axis=1)
        diff = (di - dn).reindex(alld)
        # days with no trades from anyone contribute 0 difference; pad to the split's session count
        dvals = np.r_[diff.to_numpy(), np.zeros(max(0, n_sess - len(alld)))]
        tt = dvals.mean() / (dvals.std(ddof=1) / np.sqrt(len(dvals)))
        # per trade: idea trade mean minus pooled null trade mean, Welch t
        a = Ts[Ts.variant == "idea"].ret.to_numpy(); b = Ts[Ts.variant.isin(rows.index)].ret.to_numpy()
        wt = (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b) * len(rows))   # null seeds share days: inflate its var
        print(f"    paired day diff: sum {dvals.sum():+.1f} mean {dvals.mean():+.2f} t {tt:+.2f}   per-trade gap {a.mean() - b.mean():+.2f} pp (t~{wt:+.2f})")
        out[(sp, nm)] = dict(null_pt=rows.per_trade.mean(), null_ds=rows.day_sum.mean(), null_ds_max=rows.day_sum.max(),
                             null_pt_max=rows.per_trade.max(), paired_t=tt)
    for v in ("delay30", "delay120"):
        x = r.loc[v]
        print(f"  {v}: trades {x.trades} per_trade {x.per_trade} day_sum {x.day_sum} t {x.t}")

# concentration: idea's 5 best trades, found + judged together
I = T[(T.variant == "idea") & (T.split.isin(["found", "judged"]))].copy()
tot = R[(R.variant == "idea") & (R.split.isin(["found", "judged"]))].day_sum.sum()
top = I.nlargest(5, "ret")
print("\nidea found+judged day_sum", round(tot, 1), "top5 trades", top[["split", "day", "i_in", "side", "ret", "why"]].to_dict("records"))
share_simple = 100 * top.ret.sum() / tot
J = I.drop(top.index)
n_f = int(R[(R.variant == "idea") & (R.split == "found")].sessions.iloc[0]); n_j = int(R[(R.variant == "idea") & (R.split == "judged")].sessions.iloc[0])
ds_wo = 0.0
for sp, n in (("found", n_f), ("judged", n_j)):
    x = J[J.split == sp]
    ds_wo += dayres(x, sorted(set(x.day))).sum()
share_drop = 100 * (tot - ds_wo) / tot
print(f"top-5 share: simple sum {share_simple:.1f} %, drop-and-recompound {share_drop:.1f} %  (day_sum without them {ds_wo:+.1f})")
# also the best 5 days
dd = pd.concat([dayres(I[I.split == sp], sorted(set(I[I.split == sp].day))) for sp in ("found", "judged")])
print("best 5 days share", round(100 * dd.nlargest(5).sum() / tot, 1), "%", dd.nlargest(5).round(1).to_dict())
# by month
for sp in ("found", "judged"):
    x = I[I.split == sp]
    d = dayres(x, sorted(set(x.day)))
    print(sp, "by month", d.groupby(d.index.str[:7]).sum().round(1).to_dict())
