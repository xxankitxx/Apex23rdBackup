"""s03: the single-item scan on c20_9y's own 88 trades.
For every numeric item: 5 lines (the 20/33/50/67/80 % points of the item on c20_9y), both sides = 10 conditions.
For every categorical item: one condition a value. Each condition gets the within-day shuffle p (lab.veto_test's test).
Then a FAMILY-WISE test: the returns are shuffled inside each day (the photograph stays), the whole scan is repeated,
and the best statistic of the real scan is compared with the best statistic of each shuffled scan."""
import sys
import time
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a05_breadth")
from common import NUM, CAT, PRIOR, book, shuffle_p, stats
import numpy as np
import pandas as pd

pd.set_option("display.width", 250)
pd.set_option("display.max_rows", 600)

c = book("c20_9y")
ret = c["ret_pct"].to_numpy(float)
day = c["day"].to_numpy()
print("c20_9y:", len(c), "trades,", (ret > 0).sum(), "winners, mean", round(ret.mean(), 2), "sum", round(ret.sum(), 1))

# 1. rank correlation of every numeric item with the return and with win/loss (all days pooled, and day-demeaned)
rows = []
dm = c["ret_pct"] - c.groupby("day")["ret_pct"].transform("mean")
for it in NUM:
    v = pd.to_numeric(c["w_" + it], errors="coerce")
    ok = v.notna()
    if v[ok].nunique() < 2:
        rows.append({"item": it, "n": int(ok.sum()), "note": "constant"})
        continue
    rows.append({"item": it, "n": int(ok.sum()), "prior_bad": PRIOR.get(it),
                 "rho_ret": round(v[ok].corr(c.loc[ok, "ret_pct"], method="spearman"), 3),
                 "rho_win": round(v[ok].corr((c.loc[ok, "ret_pct"] > 0).astype(float), method="spearman"), 3),
                 "rho_ret_within_day": round(v[ok].corr(dm[ok], method="spearman"), 3),
                 "mean_low_half": round(c.loc[ok & (v <= v[ok].median()), "ret_pct"].mean(), 2),
                 "mean_high_half": round(c.loc[ok & (v > v[ok].median()), "ret_pct"].mean(), 2),
                 "wr_low_half": round((c.loc[ok & (v <= v[ok].median()), "ret_pct"] > 0).mean(), 2),
                 "wr_high_half": round((c.loc[ok & (v > v[ok].median()), "ret_pct"] > 0).mean(), 2)})
cor = pd.DataFrame(rows)
print("\n== rank correlation with the trade's return (88 trades; |rho| above 0.21 is p<0.05 for ONE item) ==")
print(cor.to_string())

# 2. the conditions
conds = []   # (name, item, side, line, mask)
for it in NUM:
    v = pd.to_numeric(c["w_" + it], errors="coerce").to_numpy(float)
    ok = np.isfinite(v)
    if np.unique(v[ok]).size < 2:
        continue
    seen = set()
    for q in (0.2, 0.33, 0.5, 0.67, 0.8):
        line = float(np.quantile(v[ok], q))
        for side in ("lo", "hi"):
            m = ok & ((v < line) if side == "lo" else (v > line))
            key = (side, tuple(np.where(m)[0]))
            if m.sum() < 5 or m.sum() > len(c) - 5 or key in seen:
                continue
            seen.add(key)
            conds.append((f"{it} {'<' if side == 'lo' else '>'} {line:.4g}", it, side, line, m))
for it in CAT:
    v = c["w_" + it]
    for val in v.dropna().unique():
        m = (v == val).fillna(False).to_numpy(bool)
        if m.sum() < 5 or m.sum() > len(c) - 5:
            continue
        conds.append((f"{it} == {val!r}", it, "cat", None, m))
print("\nconditions in the scan:", len(conds))

t0 = time.time()
out = []
for name, it, side, line, m in conds:
    s = stats(c, m)
    s.update(cond=name, item=it, side=side, prior=(PRIOR.get(it) == side) if side != "cat" else None,
             p=shuffle_p(ret, day, m, n_perm=3000))
    out.append(s)
res = pd.DataFrame(out)
res["bar"] = (res["n"] >= 8) & (res["days"] >= 4) & (res["mean"] < 0) & (res["win_share"] <= 0.34) & (res["p"] <= 0.05)
print("scan took", round(time.time() - t0, 1), "s")
print("conditions with shuffle p <= 0.05:", int((res.p <= 0.05).sum()), "of", len(res), "(by chance about", round(0.05 * len(res), 1), ")")
print("conditions that clear the own-trade part of the bar (n>=8, days>=4, mean<0, winners<=34 %, p<=0.05):", int(res.bar.sum()))
cols = ["cond", "n", "days", "los", "win", "sum", "mean", "win_share", "kept_mean", "kept_wr", "p", "prior", "bar"]
print("\n== the 40 conditions with the lowest shuffle p ==")
print(res.sort_values("p").head(40)[cols].to_string())
print("\n== every condition that clears the own-trade bar ==")
print(res[res.bar].sort_values("p")[cols].to_string())
res.to_csv(r"D:\ApexOptions\data\research\16nov\agents\a05_breadth\s03_scan.csv", index=False)

# 3. family-wise: shuffle returns inside each day, redo the scan; statistic = the most negative blocked sum relative to
#    the expected blocked sum (n * day means), i.e. "loss removed beyond chance" for the best condition
M = np.array([m for *_x, m in conds], bool)                # conditions x trades
dmean = c.groupby("day")["ret_pct"].transform("mean").to_numpy(float)
exp = M @ dmean                                            # expected blocked sum if the veto knew nothing (fixed across shuffles)
obs_stat = (M @ ret) - exp
best_obs = obs_stat.min()
rng = np.random.default_rng(11)
idx_by_day = [np.where(day == d)[0] for d in np.unique(day)]
n_perm = 2000
best = np.empty(n_perm)
cnt05 = np.empty(n_perm)
# also the count of conditions whose "excess" is at least as extreme as the 5% point: a simpler summary
for k in range(n_perm):
    r = ret.copy()
    for ix in idx_by_day:
        r[ix] = ret[rng.permutation(ix)]
    st = (M @ r) - exp
    best[k] = st.min()
print(f"\n== family-wise test over the {len(conds)} conditions ==")
print(f"best condition removes {best_obs:+.1f} % beyond chance: {conds[int(obs_stat.argmin())][0]}")
print(f"share of shuffled scans whose best condition removes at least as much: {(best <= best_obs).mean():.3f}")
print("shuffled scans: best statistic 5 % / 50 % / 95 %:", np.round(np.quantile(best, [0.05, 0.5, 0.95]), 1))
