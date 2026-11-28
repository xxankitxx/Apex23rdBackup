"""s03: facts about the live pool. How long does lab.account take; how much do the five c20 books overlap; what the
live account's own trades look like on the pricing items (winners against losers); the day-level picture."""
import sys
import time
import numpy as np
import pandas as pd

sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a01_greeks")
import gk
lab = gk.lab

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
t0 = time.time()
base = lab.account()
print("lab.account seconds:", round(time.time() - t0, 1))
s = lab.summary(base, show=True)

d = gk.load()
c = d[d.book.isin(gk.C20)].copy()
c["tr_min"] = (c.trigger_t // 60).astype(int)
u = c.groupby(["day", "tr_min", "key"]).agg(n_books=("book", "nunique"), books=("book", lambda x: ",".join(sorted(x)))).reset_index()
print("\nfive-book pool: trades", len(c), "distinct (day, trigger minute, contract):", len(u))
print(u.n_books.value_counts().sort_index())
con = d[d.book == "conductor"].copy()
print("\nlive account trades:", len(con), "winners", int((con.ret_pct > 0).sum()), "sum ret", round(con.ret_pct.sum(), 1))
print(con.owner_book.value_counts())
print(con.groupby("exp").agg(n=("ret_pct", "size"), win=("ret_pct", lambda x: (x > 0).mean()), mean=("ret_pct", "mean"), sum=("ret_pct", "sum")).round(2))
its = ["w_delta_abs", "w_premium", "iv_in", "w_theta_pct", "m_theta15_pct", "w_gearing", "w_speed15", "m_x10_15", "m_z10_15", "m_p10_15",
       "m_xstop", "m_zstop5", "m_iv_rv_own", "w_e_iv_rv", "w_iv_vs_med", "w_opt_iv_chg5", "w_prem_chg5_pct", "w_prem_off_hi15_pct", "w_prem_resp1",
       "m_edge15_pct", "m_gamma_rent", "hit10", "stopped"]
for lab_, sub in (("expiry days", con[con.exp]), ("normal days", con[~con.exp])):
    g = sub.assign(res=np.where(sub.ret_pct > 0, "winner", "loser")).groupby("res")[its].median().T
    g["n_w"] = int((sub.ret_pct > 0).sum()); g["n_l"] = int((sub.ret_pct <= 0).sum())
    print(f"\nlive account, {lab_}: medians, winners against losers"); print(g.round(3))

# the day-level picture: one row per session
dayrow = con.groupby("day").agg(n=("ret_pct", "size"), wins=("ret_pct", lambda x: int((x > 0).sum())), dte=("dte_in", "first"),
                                iv=("iv_in", "median"), prem=("w_premium", "median"), theta15=("m_theta15_pct", "median"),
                                x10=("m_x10_15", "median"), speed15=("w_speed15", "median"), z10=("m_z10_15", "median"),
                                p10=("m_p10_15", "median"), iv_rv=("m_iv_rv_own", "median"), hit10=("hit10", "mean"),
                                stopped=("stopped", "mean")).round(3)
dayrow["acct_day_pct"] = pd.Series(s["by_day"])
print("\nday level (live account):"); print(dayrow)
from scipy.stats import spearmanr
for k in ("z10", "p10", "speed15", "iv_rv", "theta15", "iv"):
    for lab_, sub in (("all 13", dayrow), ("9 normal", dayrow[dayrow.dte > 0])):
        r, p = spearmanr(sub[k], sub.acct_day_pct)
        print(f"day-level Spearman {k:8s} vs account day result, {lab_}: rho {r:+.2f}  p {p:.3f}")

# calibration of the engine's own passage model and of mine
y = d[d.book == "c20_9y"].copy()
for name in ("w_po_up15", "m_p10_15"):
    y["b"] = pd.qcut(y[name], 4, duplicates="drop")
    print(f"\ncalibration of {name} on c20_9y (hit10 = the premium did reach +10 % while held):")
    print(y.groupby("b", observed=True).agg(n=("hit10", "size"), model=(name, "mean"), hit10=("hit10", "mean"), win=("ret_pct", lambda x: (x > 0).mean()),
                                            mean_ret=("ret_pct", "mean")).round(3))
