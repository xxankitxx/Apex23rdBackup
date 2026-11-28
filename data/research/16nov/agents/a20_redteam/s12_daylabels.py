"""s12: three weaknesses of the test bench itself, measured.

  1  DAY LABELS. An item that hardly moves inside a day (dte, vix, pd_range ...) can only pick DAYS. How many such
     conditions 'improve the account', and what do lab.compare and the shuffle test say about them?
  2  THE ONE TRADE OF 16 NOV. Every condition that is true for that trade gets +14.9 points for nothing (the day has
     one trade, so the shuffle test cannot object). How much of each 'finding' is that single trade?
  3  TIME CLUSTERING. Are c20_9y's results inside a day clustered in time? If so a slowly moving item blocks a block
     of neighbouring trades and the within-day shuffle (which treats the day's trades as exchangeable) is too kind.
  4  missing values: lab.veto_test lets a missing item PASS, lab.photo_admit REFUSES it. Which items does that hit?
"""
import numpy as np
import pandas as pd
import rt, rt2

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
A = pd.read_csv("col_audit.csv")
T = pd.read_parquet("scan_real.parquet")
S = rt2.Space()
days = S.days
base = S.base_vec
print("baseline by day:", dict(zip([d[5:] for d in days], base.round(1))))

# 1. day labels
lab_items = A[(A.between_share >= 0.90)].col.tolist()
print("\n1. DAY LABELS: items with >= 90 % of their variance between days:", len(lab_items))
print("  ", lab_items)
# every way of refusing whole days through a threshold on such an item (any number of trades)
y = S.y
subsets = {}
for c in lab_items:
    if rt.is_health(c):
        continue
    v = pd.to_numeric(S.df[c].astype("float64"), errors="coerce")
    dm = v.groupby(S.df.day).median()
    for thr in np.unique(dm.dropna().values):
        for op in ("<", ">"):
            blk = tuple(sorted(d for d in days if (dm.get(d, np.nan) < thr if op == "<" else dm.get(d, np.nan) > thr)))
            if 0 < len(blk) < len(days):
                subsets.setdefault(blk, []).append(f"{c} {op} {thr:g}")
rows = []
for blk, names in subsets.items():
    gain = -sum(base[days.index(d)] for d in blk)
    k = len(blk)
    better = sum(1 for d in blk if base[days.index(d)] < 0); worse = sum(1 for d in blk if base[days.index(d)] > 0)
    diff = [-base[days.index(d)] for d in blk]
    rows.append({"days_refused": k, "gain": round(gain, 1), "better": better, "worse": worse, "p_signflip": round(rt.signflip_p(diff), 4), "n_conditions": len(names),
                 "example": names[0], "which": ",".join(d[5:] for d in blk)})
D = pd.DataFrame(rows).sort_values("gain", ascending=False)
print(f"   distinct sets of whole days that a day-label threshold can refuse: {len(D)}; sets that RAISE the account: {int((D.gain > 0).sum())} "
      f"({float((D.gain > 0).mean()):.2f}); sets better on 3+ days and worse on none: {int(((D.better >= 3) & (D.worse == 0)).sum())}")
print(D.head(12).to_string(index=False))
print("   in the scan of s07 (8-30 of c20_9y's trades blocked): day-label conditions", int(T.col.isin(lab_items).sum()), ", of which improve the account",
      int(((T.col.isin(lab_items)) & (T.acc_sum_diff > 0)).sum()), ", pass every clause of the bar", int(((T.col.isin(lab_items)) & T.bar).sum()))
print("   shuffle p of the day-label conditions that improve the account: median", round(float(T[(T.col.isin(lab_items)) & (T.acc_sum_diff > 0)].p_shuffle.median()), 3))

# 2. the single trade of 16 Nov
i16 = np.flatnonzero(S.y_day == "2026-11-16")
hit = S.M9[:, i16[0]]
T["hits_16nov"] = hit
print("\n2. THE ONE TRADE OF 16 NOV: c20_9y trades that day:", len(i16), " result", S.y_ret[i16].round(1).tolist())
print(f"   conditions in the scan that block it: {int(hit.sum())} of {len(T)} ({float(hit.mean()):.2f}); among conditions passing the whole bar: {int(T[T.bar].hits_16nov.sum())} of {int(T.bar.sum())}")
acc = S.account_stats(S.Mrow)
d16 = acc["diff"][:, days.index("2026-11-16")]
T["gain_wo_16nov"] = (acc["sum_diff"] - d16).round(1)
print(f"   passing the whole bar and still improving the account without 16 Nov: {int((T.bar & (T.gain_wo_16nov > 0)).sum())}; "
      f"still better on more days than worse without 16 Nov: {int((T.bar & ((T.better - (d16 > 1e-9)) > (T.worse - (d16 < -1e-9)))).sum())}")

# 3. time clustering inside a day
r, w = S.y_ret, S.y_win.astype(float)
pairs_r, pairs_w, same = [], [], []
for ix in S.yidx:
    if len(ix) >= 3:
        for a, b in zip(ix[:-1], ix[1:]):
            pairs_r.append((r[a] - r[ix].mean(), r[b] - r[ix].mean())); pairs_w.append((w[a], w[b]))
pr = np.array(pairs_r); pw = np.array(pairs_w)
obs_r = float(np.corrcoef(pr[:, 0], pr[:, 1])[0, 1]); obs_w = float((pw[:, 0] == pw[:, 1]).mean())
rng = np.random.default_rng(1)
null_r, null_w = [], []
for _ in range(4000):
    q, qw = [], []
    for ix in S.yidx:
        if len(ix) >= 3:
            p = rng.permutation(ix)
            q += [(r[a] - r[ix].mean(), r[b] - r[ix].mean()) for a, b in zip(p[:-1], p[1:])]
            qw += [w[a] == w[b] for a, b in zip(p[:-1], p[1:])]
    q = np.array(q)
    null_r.append(np.corrcoef(q[:, 0], q[:, 1])[0, 1]); null_w.append(np.mean(qw))
print(f"\n3. TIME CLUSTERING: consecutive c20_9y trades of a day, {len(pr)} pairs: correlation of the results (day mean removed) {obs_r:+.3f} "
      f"(shuffled order: mean {np.mean(null_r):+.3f}, 95 % range [{np.quantile(null_r, .025):+.3f}, {np.quantile(null_r, .975):+.3f}], share >= observed {float(np.mean(np.array(null_r) >= obs_r)):.3f}); "
      f"same outcome win/loss {obs_w:.3f} (shuffled {np.mean(null_w):.3f}, share >= observed {float(np.mean(np.array(null_w) >= obs_w)):.3f})")

# 4. missing values
miss = A[["col", "miss_9y", "miss_pool"]].copy()
m2 = miss[(miss.miss_9y >= 0.05) & ~miss.col.map(rt.is_health)].sort_values("miss_9y", ascending=False)
print(f"\n4. MISSING: items missing on 5 % or more of c20_9y's 88 trades: {len(m2)} (lab.veto_test lets these trades pass; lab.photo_admit refuses them)")
print("  ", [(r.col[2:], round(r.miss_9y, 2)) for r in m2.itertuples()])
# what refusing-on-missing does by itself: an 'admit if item is present' rule
rows = []
for c in m2.col:
    blk = S.df[c].isna().to_numpy()
    res = rt.sim(S.arr, blk)
    v = np.array([res[d] for d in days]) - base
    yb = S.y[c].isna().to_numpy()
    rows.append({"item": c[2:], "missing_9y": int(yb.sum()), "missing_sum_ret": round(float(S.y_ret[yb].sum()), 1), "missing_wins": int(S.y_win[yb].sum()),
                 "account_if_refused": round(float(v.sum()), 1), "mins_open_median_when_missing": round(float(S.y.w_mins_open[yb].median()), 0)})
M = pd.DataFrame(rows).sort_values("account_if_refused")
print("   what the account loses or gains when a missing value alone refuses the trade (photo_admit's behaviour):")
print(M.to_string(index=False))
