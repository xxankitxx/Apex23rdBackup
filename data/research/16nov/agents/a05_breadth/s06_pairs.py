"""s06: "against the tide" conditions at NATURAL lines (zero, one half; nothing fitted), single and in pairs (AND).
16 singles + 120 pairs = 136 conditions, on c20_9y's own trades, with a family-wise shuffle test, and each one
re-tested on the disjoint sibling triggers of s05 (lines unchanged)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import book, shuffle_p, stats
import itertools
import numpy as np
import pandas as pd

pd.set_option("display.width", 260)
pd.set_option("display.max_rows", 600)

c = book("c20_9y")
sib = pd.read_pickle(r"D:\ApexOptions\data\research\16nov\agents\a05_breadth\sib_disjoint.pkl")
print("c20_9y return distribution:", np.round(np.quantile(c.ret_pct, [0, .1, .25, .5, .75, .9, 1]), 1))
print("trades above +30 %:", int((c.ret_pct > 30).sum()), "sum", round(c.ret_pct[c.ret_pct > 30].sum(), 1),
      "| the rest sum", round(c.ret_pct[c.ret_pct <= 30].sum(), 1))
print("losers: full stops (ret <= -12):", int((c.ret_pct <= -12).sum()), "| small losers:", int(((c.ret_pct > -12) & (c.ret_pct <= 0)).sum()))

A = {"breadth_dir<0.5": lambda d: d.w_breadth_dir < 0.5,
     "breadth_net<0": lambda d: d.w_breadth_net < 0,
     "hw_n_with<=6": lambda d: d.w_hw_n_with <= 6,
     "lead3_agree<=1": lambda d: d.w_lead3_agree <= 1,
     "bn300<0": lambda d: d.w_bn300 < 0,
     "fn300<0": lambda d: d.w_fn300 < 0,
     "ep_with==False": lambda d: d.w_ep_with == False,  # noqa: E712
     "lead1_move300<0": lambda d: d.w_lead1_move300 < 0,
     "breadth900_dir<0.5": lambda d: d.w_breadth900_dir < 0.5,
     "wmove60<0": lambda d: d.w_wmove60 < 0,
     "bn_minus_nifty300<0": lambda d: d.w_bn_minus_nifty300 < 0,
     "breadth_chg5<0": lambda d: d.w_breadth_chg5 < 0,
     "dom_z<0": lambda d: d.w_dom_z < 0,
     "bank_z<0": lambda d: d.w_bank_z < 0,
     "hw_book_imb<0": lambda d: d.w_hw_book_imb < 0,
     "hw_at_ext30<0.05": lambda d: d.w_hw_at_ext30 < 0.05}


def mk(d, names):
    m = np.ones(len(d), bool)
    for n in names:
        m &= A[n](d).fillna(False).to_numpy(bool)
    return m


conds = [(n,) for n in A] + list(itertools.combinations(A, 2))
ret, day = c.ret_pct.to_numpy(float), c.day.to_numpy()
out, masks = [], []
for names in conds:
    m = mk(c, names)
    s = stats(c, m)
    if s["n"] < 5:
        continue
    ms = mk(sib, names)
    ss = stats(sib, ms)
    s.update(cond=" and ".join(names), p=shuffle_p(ret, day, m, n_perm=3000),
             sib_n=ss.get("n", 0), sib_los=ss.get("los"), sib_win=ss.get("win"), sib_mean=ss.get("mean"), sib_days=ss.get("days"),
             sib_p=shuffle_p(sib.ret_pct, sib.day, ms, n_perm=3000) if ss.get("n", 0) >= 3 else None)
    out.append(s)
    masks.append(m)
res = pd.DataFrame(out)
res["bar_own"] = (res.n >= 8) & (res.days >= 4) & (res["mean"] < 0) & (res.win_share <= 0.34) & (res.p <= 0.05)
cols = ["cond", "n", "days", "los", "win", "sum", "mean", "win_share", "kept_mean", "p", "sib_n", "sib_days", "sib_los", "sib_win",
        "sib_mean", "sib_p", "bar_own"]
print(f"\nconditions tested: {len(res)} (of {len(conds)}; the rest block fewer than 5 trades)")
print("with shuffle p <= 0.05:", int((res.p <= 0.05).sum()), "(by chance about", round(0.05 * len(res), 1), ")")
print("\n== the 16 single natural-line conditions ==")
print(res[~res.cond.str.contains(" and ")][cols].to_string())
print("\n== the 30 pairs with the lowest shuffle p on c20_9y ==")
print(res[res.cond.str.contains(" and ")].sort_values("p").head(30)[cols].to_string())
print("\n== clear the own-trade bar on c20_9y ==")
print(res[res.bar_own].sort_values("p")[cols].to_string())
print("\n== clear the own-trade bar AND lose on the disjoint sibling triggers too (sib_mean < 0, sib winners <= half) ==")
both = res[res.bar_own & (res.sib_mean < 0) & (res.sib_win <= res.sib_los)]
print(both.sort_values("p")[cols].to_string())
res.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a05_breadth\s06_pairs.csv", index=False)

# family-wise: best "loss removed beyond chance" over the whole set against shuffled returns
M = np.array(masks, bool)
dmean = c.groupby("day")["ret_pct"].transform("mean").to_numpy(float)
exp = M @ dmean
obs = (M @ ret) - exp
rng = np.random.default_rng(5)
idx = [np.where(day == d)[0] for d in np.unique(day)]
best = np.empty(2000)
minp_like = np.empty(2000)
sd = np.sqrt(np.maximum(M.sum(1), 1))
for k in range(2000):
    r = ret.copy()
    for ix in idx:
        r[ix] = ret[rng.permutation(ix)]
    st = (M @ r) - exp
    best[k] = st.min()
    minp_like[k] = (st / sd).min()
print(f"\nfamily-wise: best condition removes {obs.min():+.1f} % beyond chance ({res.cond.iloc[int(obs.argmin())]}); "
      f"share of shuffled scans at least as good: {(best <= obs.min()).mean():.3f}")
print(f"family-wise on the per-trade-scaled statistic: {(minp_like <= (obs / sd).min()).mean():.3f} "
      f"({res.cond.iloc[int((obs / sd).argmin())]})")
