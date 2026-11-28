"""s14: the sister-index near-miss, fn300 < 0 (Fin Nifty moved against the trade over the last 5 minutes).
Is the item alive on every day (many exact zeros)? What does it block, day by day? Does Bank Nifty say the same?"""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import book, shuffle_p, stats, lab
import conds as C
import numpy as np
import pandas as pd

pd.set_option("display.width", 260)
pd.set_option("display.max_rows", 600)
c = book("c20_9y")
pool = C.pool_trades()
base = lab.account()
days = sorted(base)
sib = pd.read_pickle(r"D:\ApexOptions\data\research\16nov\agents\a05_breadth\sib_disjoint.pkl")
df = lab.trades()

print("== is the Fin Nifty item alive? share of ALL trades of ALL books with an exact zero, by day ==")
t = df.groupby("day").agg(n=("w_fn300", "size"), fn300_zero=("w_fn300", lambda x: round(float((x == 0).mean()), 2)),
                          fn60_zero=("w_fn60", lambda x: round(float((x == 0).mean()), 2)),
                          bn300_zero=("w_bn300", lambda x: round(float((x == 0).mean()), 2)),
                          bn60_zero=("w_bn60", lambda x: round(float((x == 0).mean()), 2)),
                          fn300_nan=("w_fn300", lambda x: round(float(x.isna().mean()), 2)))
print(t.to_string())
print("\nc20_9y: fn300 == 0 on", int((c.w_fn300 == 0).sum()), "of", len(c), "trades; < 0 on", int((c.w_fn300 < 0).sum()), "; > 0 on", int((c.w_fn300 > 0).sum()))
print(c.groupby("day").agg(n=("ret_pct", "size"), zero=("w_fn300", lambda x: int((x == 0).sum())), neg=("w_fn300", lambda x: int((x < 0).sum())),
                           pos=("w_fn300", lambda x: int((x > 0).sum()))).T.to_string())
for nm, sel in (("fn300 < 0", c.w_fn300 < 0), ("fn300 == 0", c.w_fn300 == 0), ("fn300 > 0", c.w_fn300 > 0)):
    g = c[sel]
    print(f"  {nm}: n {len(g)}, winners {(g.ret_pct > 0).sum()}, mean {g.ret_pct.mean():.2f}, sum {g.ret_pct.sum():.1f}, days {g.day.nunique()}")

m = (c.w_fn300 < 0).to_numpy()
print("\n== the blocked c20_9y trades (fn300 < 0) ==")
print(c.loc[m, ["day", "time_in", "rr", "ret_pct", "reason", "w_fn300", "w_fn60", "w_bn300", "w_nifty60", "w_bank_z", "w_breadth_dir", "w_mins_open"]].to_string())
print("\n== line sensitivity (own trades and account) ==")
rows = []
for line in (-0.15, -0.10, -0.05, -0.02, 0.0, 0.0001, 0.05):
    cond = (("fn300", "<", line),)
    mm = C.mask(c, cond)
    s = stats(c, mm)
    r = C.account_with(pool, C.mask(pool, cond))
    diff = [r[d]["ret_day_pct"] - base[d]["ret_day_pct"] for d in days]
    ms = C.mask(sib, cond)
    ss = stats(sib, ms)
    rows.append({"block if fn300 <": line, "n": s["n"], "days": s.get("days"), "los": s.get("los"), "win": s.get("win"), "sum": s.get("sum"),
                 "p": round(shuffle_p(c.ret_pct, c.day, mm, n_perm=3000), 4), "acct_diff": round(sum(diff), 1),
                 "better": sum(v > 1e-9 for v in diff), "worse": sum(v < -1e-9 for v in diff), "diff_wo_best": round(sum(diff) - max(diff), 1),
                 "diff_wo_worst": round(sum(diff) - min(diff), 1), "sib_n": ss.get("n"), "sib_los": ss.get("los"), "sib_win": ss.get("win"),
                 "sib_sum": ss.get("sum")})
print(pd.DataFrame(rows).to_string())
print("\n== the same idea on Bank Nifty and on Nifty itself (if Fin Nifty is real, Bank Nifty should agree) ==")
rows = []
for it, line in (("bn300", 0.0), ("bn300", -0.05), ("bn60", 0.0), ("fn60", 0.0), ("nifty60", 0.0), ("bn_minus_nifty300", 0.0), ("bank_z", 0.0)):
    cond = ((it, "<", line),)
    mm = C.mask(c, cond)
    s = stats(c, mm)
    r = C.account_with(pool, C.mask(pool, cond))
    diff = [r[d]["ret_day_pct"] - base[d]["ret_day_pct"] for d in days]
    ms = C.mask(sib, cond)
    ss = stats(sib, ms)
    rows.append({"cond": C.name(cond), "n": s["n"], "days": s.get("days"), "los": s.get("los"), "win": s.get("win"), "sum": s.get("sum"),
                 "p": round(shuffle_p(c.ret_pct, c.day, mm, n_perm=3000), 4), "acct_diff": round(sum(diff), 1),
                 "better": sum(v > 1e-9 for v in diff), "worse": sum(v < -1e-9 for v in diff), "sib_n": ss.get("n"), "sib_los": ss.get("los"),
                 "sib_win": ss.get("win"), "sib_sum": ss.get("sum")})
print(pd.DataFrame(rows).to_string())
print("\ncorrelation of fn300 with bn300 on c20_9y where fn300 != 0:", round(c.loc[c.w_fn300 != 0, "w_fn300"].corr(c.loc[c.w_fn300 != 0, "w_bn300"]), 3))
print("sign agreement fn300 vs bn300 where fn300 != 0:", round(float((np.sign(c.w_fn300) == np.sign(c.w_bn300))[c.w_fn300 != 0].mean()), 2))
