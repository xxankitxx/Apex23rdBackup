"""s18: tests for proposal P2 (quiet retest in the last two sessions of the weekly contract).
(a) within-day shuffle on the book's own trades of those 7 sessions; (b) account-level random admission of the same
number of the book's trades on each of those sessions (300 draws); (c) the added trades; (d) the breakout books by
day type (does the whole breakout group bleed on ordinary days?)."""
import sys, random, json
from harness import *
import pandas as pd, numpy as np
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
book = "spot_dc12_t12"
df = lab.trades()
def near_row(r): return (r["w_dte"] == 0) or bool(r["w_day_before_expiry"])
print("(a) own trades, block the hot retests of the last two sessions:")
o = lab.veto_test(lambda r: near_row(r) and r["w_rv_ratio"] >= 1.0, books=[book], n_perm=5000)
g = df[(df.book == book)].copy(); g["near"] = g.apply(near_row, axis=1); g["quiet"] = g.w_rv_ratio < 1
x = g[g.near & g.quiet]
print(f"    near & quiet own trades: n {len(x)} on {x.day.nunique()} days, win {x.win.mean():.2f}, mean {x.ret_pct.mean():+.2f}, sum {x.ret_pct.sum():+.1f}, days positive {(x.groupby('day').ret_pct.sum() > 0).sum()}")

fQN = lambda w, trig, taken: w["rv_ratio"] < 1.0 and (w["dte"] == 0 or bool(w["day_before_expiry"]))
row, r = run([book], {book: fQN})
add = [t for d in r for t in r[d]["trades"] if t["src"] == book]
a = pd.DataFrame([{"ret": t["ret_pct"], "hold": (t["t_out"] - t["t_in"]) / 60} for t in add])
print(f"(c) added in the account: {len(a)}; winners {int((a.ret > 0).sum())} avg {a[a.ret > 0].ret.mean():+.2f} %; losers {int((a.ret <= 0).sum())} avg {a[a.ret <= 0].ret.mean():+.2f} %; worst {a.ret.min():+.1f}; best {a.ret.max():+.1f}; median hold {a.hold.median():.1f} min")

print("(b) account-level random admission on the same sessions:")
B = lab.books_by_day(); b0 = base()
NEAR = ["2026-10-19", "2026-10-26", "2026-10-27", "2026-11-03", "2026-11-06", "2026-11-09", "2026-11-16"]
ids = {d: [t["t_in"] for t in B[d][book]["trades"]] for d in NEAR}
nq = {d: sum(1 for t in B[d][book]["trades"] if t["weather_trig"].get("rv_ratio") is not None and t["weather_trig"]["rv_ratio"] < 1.0) for d in NEAR}
rnd = random.Random(5); res = []
for k in range(300):
    pick = set()
    for d in NEAR:
        pick |= set(rnd.sample(ids[d], nq[d]))
    rr = lab.account(members=lab.LIVE_POOL + [book], admit=lambda trig, m, t, taken, books: None if (m["book"] != book or t["t_in"] in pick) else "no", days=NEAR)
    diff = [rr[d]["ret_day_pct"] - b0[d]["ret_day_pct"] for d in NEAR]
    ad = [t for d in rr for t in rr[d]["trades"] if t["src"] == book]
    res.append({"dSum": sum(diff), "add_sum": sum(t["ret_pct"] for t in ad), "add_win": sum(1 for t in ad if t["pnl_rs"] > 0) / max(len(ad), 1)})
R = pd.DataFrame(res)
for k, real in (("dSum", row["dSum"]), ("add_sum", row["add_sumret"]), ("add_win", row["add_W"] / row["add_n"])):
    print(f"    {k:8s} real {real:+8.2f}  random mean {R[k].mean():+8.2f} sd {R[k].std():.2f}  share of random >= real {(R[k] >= real - 1e-9).mean():.3f}")

print("(d) breakout-type books by day type (own trades): sum of ret %, days positive / days")
s = df[df.book.isin(["spot_dc12_t12", "spot_dc12_t12_first", "spot_ft_prem10", "spot_orb45", "spot_pb45"])].copy()
s["daytype"] = np.where(s.expiry_day, "1 expiry", np.where(s.w_day_before_expiry.fillna(False).astype(bool), "2 day before", "3 ordinary"))
def cell(x):
    bd = x.groupby("day").ret_pct.sum()
    return pd.Series({"n": len(x), "win": round(x.win.mean(), 2), "mean": round(x.ret_pct.mean(), 2), "sum": round(x.ret_pct.sum(), 1), "days+": f"{int((bd > 0).sum())}/{len(bd)}"})
print(s.groupby(["book", "daytype"]).apply(cell, include_groups=False).to_string())
