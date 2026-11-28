"""s07: the WHOLE single-item veto space on the real data (every item x threshold x direction blocking 8-30 of
c20_9y's 88 trades; the veto applies to all five pool books). For each: what it removes from c20_9y's own trades, the
shuffle p (lab.veto_test's test), the account effect, and whether it passes every clause of the brief's veto bar.
Writes scan_real.parquet."""
import sys, time
import numpy as np
import pandas as pd
import rt, rt2

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400)
t0 = time.time()
S = rt2.Space()
print("conditions", len(S.conds), "items", len({c[0] for c in S.conds}), "events", len(S.ev), "pool rows", len(S.df), "load s", round(time.time() - t0, 1))
# vectorised simulator against the scalar one (which s06 checked against lab.account)
rng = np.random.default_rng(3)
chk = rng.choice(len(S.conds), 300, replace=False)
A = S.sim_many(S.Mrow[chk])
worst = 0.0
for a, j in zip(A, chk):
    ref = rt.sim(S.arr, S.Mrow[j])
    worst = max(worst, max(abs(a[i] - ref[d]) for i, d in enumerate(S.days)))
print("vectorised simulator vs scalar on 300 conditions: largest day difference (points)", worst)
own = S.own_stats(S.M9)
acc = S.account_stats(S.Mrow)
acc_ev = S.account_stats(S.Mev[:, S.ev_of_row])
print("event-level photograph instead of each book's own: sum_diff identical on", round(float((np.abs(acc['sum_diff'] - acc_ev['sum_diff']) < 1e-6).mean()), 3),
      "of conditions; corr", round(float(np.corrcoef(acc['sum_diff'], acc_ev['sum_diff'])[0, 1]), 4))
sh = rt.Shuffler(S.y_day, S.y_ret, n_perm=5000, seed=7)
p = np.array([sh.p(m) for m in S.M9])
T = pd.DataFrame({"col": [c[0] for c in S.conds], "op": [c[1] for c in S.conds], "val": [str(c[2]) for c in S.conds],
                  "k": own["k"], "ndays": own["ndays"], "blk_sum": own["sum"].round(1), "blk_wins": own["wins"].astype(int), "z": own["z"].round(3),
                  "p_shuffle": p, "acc_sum_diff": acc["sum_diff"].round(1), "better": acc["better"], "worse": acc["worse"]})
T["p_signflip"] = [rt.signflip_p(d) for d in acc["diff"]]
T["acc_wo_best"] = (acc["sum_diff"] - acc["diff"].max(1)).round(1)
T["pre"] = S.prefilter(own, acc)
T["bar"] = T.pre & (T.p_shuffle <= 0.05)
T.to_parquet("scan_real.parquet", index=False)
print("seconds", round(time.time() - t0, 1))
print("\nall", len(T), "conditions. Account improvement (points, 13 days): quantiles")
print(T.acc_sum_diff.quantile([.01, .05, .25, .5, .75, .9, .95, .99, .999, 1]).round(1).to_dict())
print("share that improve the account at all:", round(float((T.acc_sum_diff > 0).mean()), 3))
print("shuffle p: share <= 0.05:", round(float((T.p_shuffle <= 0.05).mean()), 4), " <= 0.01:", round(float((T.p_shuffle <= 0.01).mean()), 4), " min", T.p_shuffle.min())
print("pass every clause of the bar:", int(T.bar.sum()), "conditions on", T[T.bar].col.nunique(), "items")
print("pass the bar without the shuffle clause:", int(T.pre.sum()), "on", T[T.pre].col.nunique(), "items")
# one draw = a random item, then a random threshold of it (the charter's wording)
w = 1.0 / T.groupby("col").col.transform("size") / T.col.nunique()
rng = np.random.default_rng(5)
draw = rng.choice(len(T), 200000, p=w / w.sum())
R = T.iloc[draw]
print("\nRANDOM VETO = a random item, then a random threshold (200,000 draws)")
print("account improvement quantiles:", R.acc_sum_diff.quantile([.05, .25, .5, .75, .9, .95, .99, .999]).round(1).to_dict())
print("share improving the account:", round(float((R.acc_sum_diff > 0).mean()), 3), " share passing the whole bar:", round(float(R.bar.mean()), 4))
q99 = R.acc_sum_diff.quantile(.99)
top = R[R.acc_sum_diff >= q99]
print(f"best 1 % by account improvement (>= {q99:+.1f}): improvement median {top.acc_sum_diff.median():+.1f}, max {top.acc_sum_diff.max():+.1f}; "
      f"shuffle p median {top.p_shuffle.median():.4f}, 90th pct {top.p_shuffle.quantile(.9):.4f}, share p<=0.05 {float((top.p_shuffle <= .05).mean()):.3f}; "
      f"days better median {top.better.median():.0f}, worse median {top.worse.median():.0f}; sign-flip p median {top.p_signflip.median():.3f}; pass bar {float(top.bar.mean()):.3f}")
qp = R.p_shuffle.quantile(.01)
topp = R[R.p_shuffle <= qp]
print(f"best 1 % by shuffle p (<= {qp:.4f}): account improvement median {topp.acc_sum_diff.median():+.1f}, 10th pct {topp.acc_sum_diff.quantile(.1):+.1f}")
for N in (20, 50, 100, 200, 500, 1000):
    best = np.array([R.acc_sum_diff.to_numpy()[rng.integers(0, len(R), N)].max() for _ in range(2000)])
    bp = np.array([R.p_shuffle.to_numpy()[rng.integers(0, len(R), N)].min() for _ in range(2000)])
    print(f"  best of {N:4d} random vetoes: account improvement median {np.median(best):+.1f}, 95th pct {np.quantile(best, .95):+.1f}; smallest shuffle p median {np.median(bp):.4f}")
print("\nthe 25 best by account improvement:")
print(T.sort_values("acc_sum_diff", ascending=False).head(25).to_string(index=False))
print("\nthe 25 with the smallest shuffle p:")
print(T.sort_values(["p_shuffle", "z"]).head(25).to_string(index=False))
print("\nitems with a condition that passes the whole bar (best condition per item):")
bb = T[T.bar].sort_values("acc_sum_diff", ascending=False).groupby("col").head(1)
print(bb.to_string(index=False))
