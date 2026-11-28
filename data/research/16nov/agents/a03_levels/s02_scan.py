"""s02: univariate scan of every level feature on c20_9y's own 88 trades.
Grid declared before looking: block if f < q20/q25/q33, block if f > q67/q75/q80 (pooled quantiles), binaries both ways,
and for the 'room in units of the +10 % move' features the fixed cuts < 0.5, < 1, < 1.5, < 2.
Shuffle test = the lab's (returns shuffled within the day), 5,000 times, plus a family-wise test over the whole grid."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov\agents\a03_levels")
import common as C
import numpy as np
import pandas as pd
from scipy import stats

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 600); pd.set_option("display.max_columns", 40)
BOOK = sys.argv[1] if len(sys.argv) > 1 else "c20_9y"
df = C.table([BOOK])
print(BOOK, "trades", len(df), "winners", int((df.ret_pct > 0).sum()), "sum", round(df.ret_pct.sum(), 1), "mean", round(df.ret_pct.mean(), 2))
R = C.perm_returns(df, 5000, 7)
feats = [c for c in df.columns if c.startswith("f_")]

# 1. rank correlation with the result, raw and within-day (the day's mean taken out of both sides)
rows = []
dm = lambda s: s - s.groupby(df["day"]).transform("mean")  # noqa: E731
for f in feats:
    x = df[f].astype(float)
    ok = x.notna()
    if ok.sum() < 20 or x[ok].nunique() < 3:
        rows.append((f, int(ok.sum()), np.nan, np.nan, np.nan, np.nan)); continue
    rho, p = stats.spearmanr(x[ok], df.ret_pct[ok])
    rho2, p2 = stats.spearmanr(dm(x[ok].rank()), dm(df.ret_pct[ok].rank()))
    rows.append((f, int(ok.sum()), round(rho, 3), round(p, 3), round(rho2, 3), round(p2, 3)))
cor = pd.DataFrame(rows, columns=["feature", "n", "rho", "p", "rho_within_day", "p_within"])
print("\nSpearman rank correlation of each feature with ret_pct (positive = more of it, better trade)")
print(cor.sort_values("p").to_string(index=False))

# 2. the grid
conds = []
for f in feats:
    x = df[f].astype(float)
    ok = x.notna()
    u = x[ok].nunique()
    if u <= 2:
        for v in sorted(x[ok].unique()):
            conds.append((f"{f} == {v:g}", (x == v).to_numpy()))
        continue
    if f.endswith("_x10"):
        for cut in (0.5, 1.0, 1.5, 2.0):
            conds.append((f"{f} < {cut:g}", (x < cut).to_numpy()))
    for q in (0.20, 0.25, 0.33):
        cut = x[ok].quantile(q)
        conds.append((f"{f} < {cut:.2f} (q{int(q*100)})", (x < cut).to_numpy()))
    for q in (0.67, 0.75, 0.80):
        cut = x[ok].quantile(q)
        conds.append((f"{f} > {cut:.2f} (q{int(q*100)})", (x > cut).to_numpy()))
rows, Z = [], []
for name, m in conds:
    s = C.veto_stats(df, m, R)
    if s["n"] < 5:
        continue
    S = m.astype(float) @ R
    sd = S.std()
    Z.append((S - S.mean()) / sd if sd > 0 else np.zeros_like(S))
    rows.append((name, s["n"], s["days"], s["lose"], s["win"], round(s["win_share"], 2), round(s["sum"], 1), round(s["mean"], 2),
                 round(s["p"], 4), round(s["z"], 2)))
g = pd.DataFrame(rows, columns=["block if", "n", "days", "losers", "winners", "win_share", "sum_ret", "mean_ret", "p_shuffle", "z"])
Z = np.array(Z)
print(f"\nconditions tested: {len(g)} (of {len(conds)} declared; the rest block fewer than 5 trades)")
fw_min = Z.min(axis=0)
obs_min = g["z"].min()
print(f"family-wise: the best z in the grid is {obs_min:.2f}; a shuffled world gives a best z that low or lower in "
      f"{(fw_min <= obs_min).mean():.3f} of 5,000 shuffles")
print(f"conditions with shuffle p <= 0.05: {(g.p_shuffle <= 0.05).sum()} (expected by chance about {0.05*len(g):.0f}); "
      f"p <= 0.01: {(g.p_shuffle <= 0.01).sum()} (chance {0.01*len(g):.0f})")
bar = g[(g.n >= 8) & (g.days >= 4) & (g.mean_ret < 0) & (g.win_share <= 0.36) & (g.p_shuffle <= 0.05)]
print("\nconditions that meet the own-trades part of the bar (n>=8, days>=4, mean<0, winners<=~1/3, p<=0.05):")
print(bar.sort_values("p_shuffle").to_string(index=False))
print("\nthe 40 lowest shuffle p, whatever else:")
print(g.sort_values("p_shuffle").head(40).to_string(index=False))
print("\nthe 15 WORST (the veto would remove money: highest sum blocked):")
print(g.sort_values("sum_ret", ascending=False).head(15).to_string(index=False))
g.to_csv(rf"D:\ApexOptions\data\research\16nov\agents\a03_levels\out_s02_grid_{BOOK}.csv", index=False)
