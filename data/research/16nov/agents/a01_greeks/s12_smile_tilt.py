"""s12: one theme came up five times in the scans: the bought option's IV against ATM and against the other side.
(own IV rising / above ATM = winners; own IV falling, the OPPOSITE leg's IV rising = losers.)  Is it one real thing?

1 each item of the theme, direction-adjusted where needed, within-day permutation p (c20_9y and the live account)
2 six yes/no versions as vetoes (written after seeing the scans: POST HOC, counted as such), own trades + account
"""
import sys
import time
import numpy as np
import pandas as pd
from scipy.stats import rankdata

t0 = time.time()
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a01_greeks")
import gk
lab = gk.lab

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_columns", 60)
d = gk.load()
sgn = np.where(d.rr == "CE", -1.0, 1.0)            # rr100 and skew_atm are put IV minus call IV: good for a PUT buyer when high
d["t_rr_with"] = d.w_rr100.astype(float) * sgn
d["t_skew_with"] = d.w_skew_atm.astype(float) * sgn
d["t_opp_iv_chg1_neg"] = -d.w_opp_iv_chg1.astype(float)
d["t_own_minus_opp_chg1"] = d.w_opt_iv_chg1.astype(float) - d.w_opp_iv_chg1.astype(float)
THEME = ["w_opt_iv_chg5", "w_opt_iv_chg1", "w_opt_iv_vs_atm", "t_opp_iv_chg1_neg", "t_own_minus_opp_chg1", "w_rr100", "t_rr_with", "w_skew_atm",
         "t_skew_with", "w_svi_res", "w_prem_resp1"]
rng = np.random.default_rng(7)


def within_day_p(sub, x, n_perm=4000):
    ret = sub.ret_pct.values.astype(float)
    ok = np.isfinite(x)
    days = sub.day.values
    xr = rankdata(x[ok]); xz = (xr - xr.mean()) / xr.std()
    rr = rankdata(ret[ok]); rho = float(np.corrcoef(xr, rr)[0, 1])
    idx = [np.where(days[ok] == dd)[0] for dd in np.unique(days[ok])]
    r0 = ret[ok]
    hits = 0
    for _ in range(n_perm):
        p = r0.copy()
        for ix in idx:
            p[ix] = r0[rng.permutation(ix)]
        pr = rankdata(p)
        hits += abs(float(((pr - pr.mean()) / pr.std()) @ xz / len(xz))) >= abs(rho) - 1e-12
    return rho, hits / n_perm, int(ok.sum())


print("1. the items of the theme: Spearman with the result and within-day p")
rows = []
for bk in ("c20_9y", "conductor"):
    y = d[d.book == bk].reset_index(drop=True)
    for c in THEME:
        for lab_, sub in (("all", y), ("expiry", y[y.exp]), ("normal", y[~y.exp])):
            rho, p, n = within_day_p(sub.reset_index(drop=True), pd.to_numeric(sub[c], errors="coerce").values.astype(float), 1500)
            rows.append({"book": bk, "item": c, "sample": lab_, "n": n, "rho": round(rho, 3), "p": round(p, 3)})
o = pd.DataFrame(rows).pivot_table(index=["book", "item"], columns="sample", values=["rho", "p"]).round(3)
print(o.to_string())
# one composite, only to ask whether the theme as a whole is there (NOT a proposal: the owner wants no scores)
for bk in ("c20_9y", "conductor"):
    y = d[d.book == bk].reset_index(drop=True)
    comp = np.nanmean(np.vstack([rankdata(pd.to_numeric(y[c], errors="coerce").fillna(pd.to_numeric(y[c], errors="coerce").median()).values) for c in
                                 ("w_opt_iv_chg5", "w_opt_iv_vs_atm", "t_opp_iv_chg1_neg")]), axis=0)
    for lab_, m in (("all", np.ones(len(y), bool)), ("expiry", y.exp.values), ("normal", ~y.exp.values)):
        rho, p, n = within_day_p(y[m].reset_index(drop=True), comp[m], 3000)
        print(f"  composite rank of (own IV 5-min change, own IV minus ATM, minus the other leg's 1-min IV change), {bk}, {lab_}: rho {rho:+.3f}, within-day p {p:.3f}, n {n}")
print("seconds", round(time.time() - t0, 1))

print("\n2. six post-hoc yes/no versions (n / days / winners / mean / z / p on own trades; then the live account)")
VETO = {"S1 own IV down and other leg's IV up, last minute": "(opt_iv_chg1 < 0) & (opp_iv_chg1 > 0)",
        "S2 the same, by 0.1 point each": "(opt_iv_chg1 <= -0.1) & (opp_iv_chg1 >= 0.1)",
        "S3 own IV below ATM and other leg's IV rising": "(opt_iv_vs_atm < 0) & (opp_iv_chg1 > 0)",
        "S4 other leg's IV up 0.2 or more in the last minute": "opp_iv_chg1 >= 0.2",
        "S5 own IV down 0.5 in 5 min and other leg's IV rising": "(opt_iv_chg5 <= -0.5) & (opp_iv_chg1 > 0)",
        "S6 own IV below ATM by 0.2 or more": "opt_iv_vs_atm <= -0.2"}
gk.fast_books()
base = lab.account()
for bk in ("c20_9y", "conductor"):
    y = d[d.book == bk].reset_index(drop=True)
    ns = gk.namespace(y)
    for k, e in VETO.items():
        st = gk.veto_stats(y, gk.block_mask(y, e, ns), n_perm=3000)
        print(f"  {bk:9s} {k:55s} {st['n']:3d} / {st['days']:2d} / {st['winners']:2d} / {st['mean']:+6.2f} / {st['z']:+5.2f} / {st['p']:.3f}")
for k, e in VETO.items():
    res = lab.account(admit=gk.veto_admit(e.replace("&", "and")))
    s = lab.summary(res); c = lab.compare(res, base, show=False)
    print(f"  account {k:55s} sum {s['sum_pct']:+7.1f} ({c['sum_diff']:+6.1f}), better {c['better']}, worse {c['worse']}, trades {s['trades']}, "
          f"winners {s['winners']}, losers {s['losers']}, without best day {s['sum_without_best_day']:+.1f} | " + " ".join(f"{v:+.0f}" for v in c["by_day"].values()))
print("seconds", round(time.time() - t0, 1))
