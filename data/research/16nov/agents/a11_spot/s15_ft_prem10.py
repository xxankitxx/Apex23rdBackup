"""s15: spot_ft_prem10 (first-touch break, +-10 % premium bracket) in the RANGE / COMPRESSION regime: by day in the
account, own trades by regime label, by half, and together with the quiet retest."""
import sys, json
from harness import *
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
df = lab.trades()
RC = ("RANGE", "COMPRESSION")
g = df[df.book == "spot_ft_prem10"].copy()
print("own trades by regime label:")
print(g.groupby("w_regime").agg(n=("ret_pct", "size"), days=("day", "nunique"), win=("win", "mean"), mean=("ret_pct", "mean"), sum=("ret_pct", "sum")).round(2).to_string())
g["rc"] = g.w_regime.isin(RC)
rows = []
for d, x in g.groupby("day"):
    a, b = x[x.rc], x[~x.rc]
    rows.append({"day": d[5:], "n_rc": len(a), "win_rc": round(a.win.mean(), 2), "sum_rc": round(a.ret_pct.sum(), 1), "n_other": len(b), "win_other": round(b.win.mean(), 2), "sum_other": round(b.ret_pct.sum(), 1)})
t = pd.DataFrame(rows); print(t.to_string(index=False))
print("days RC sum > 0:", int((t.sum_rc > 0).sum()), "; days RC win rate > other:", int((t.win_rc > t.win_other).sum()), "of", len(t))
days = sorted(g.day.unique())
for nm, dd in (("first 6", days[:6]), ("last 7", days[6:])):
    x = g[g.day.isin(dd)]
    print(f"  {nm}: RC n {x.rc.sum()} win {x[x.rc].win.mean():.2f} mean {x[x.rc].ret_pct.mean():+.2f} | other n {(~x.rc).sum()} win {x[~x.rc].win.mean():.2f} mean {x[~x.rc].ret_pct.mean():+.2f}")
# same entries, other exit (12-pt trail): the first-touch twin
h = df[df.book == "spot_dc12_t12_first"].copy(); h["rc"] = h.w_regime.isin(RC)
print("same entry with the 12-pt trail exit (spot_dc12_t12_first):", h.groupby("rc").agg(n=("ret_pct", "size"), win=("win", "mean"), mean=("ret_pct", "mean"), sum=("ret_pct", "sum")).round(2).to_dict("index"))
print("\nin the account:")
fRC = lambda w, trig, taken: w["regime"] in RC
fQ = lambda w, trig, taken: w["rv_ratio"] < 1.0
for name, books, conds in (("ft_prem10 | RNG/COMP", ["spot_ft_prem10"], {"spot_ft_prem10": fRC}),
                           ("ft_prem10 | COMPRESSION only", ["spot_ft_prem10"], {"spot_ft_prem10": lambda w, trig, taken: w["regime"] == "COMPRESSION"}),
                           ("ft_prem10 | RANGE only", ["spot_ft_prem10"], {"spot_ft_prem10": lambda w, trig, taken: w["regime"] == "RANGE"}),
                           ("ft_prem10 | RNG/COMP & rv<1", ["spot_ft_prem10"], {"spot_ft_prem10": lambda w, trig, taken: w["regime"] in RC and w["rv_ratio"] < 1.0}),
                           ("t12 quiet + ft_prem10 RNG/COMP", ["spot_dc12_t12", "spot_ft_prem10"], {"spot_dc12_t12": fQ, "spot_ft_prem10": fRC}),
                           ("ft_prem10 RNG/COMP + t12 quiet", ["spot_ft_prem10", "spot_dc12_t12"], {"spot_dc12_t12": fQ, "spot_ft_prem10": fRC})):
    row, r = run(books, conds)
    print(fmt(name, row)[:330])
    print("     diff by day: " + "  ".join(f"{d[5:]} {v:+.0f}" for d, v in row["by_day_diff"].items()))
    own = {}
    for d in r:
        for t_ in r[d]["trades"]:
            own[t_["src"]] = own.get(t_["src"], 0) + 1
    print("     owners:", own)
o = lab.veto_test(lambda rr: rr["w_regime"] not in RC, books=["spot_ft_prem10"], n_perm=5000)
