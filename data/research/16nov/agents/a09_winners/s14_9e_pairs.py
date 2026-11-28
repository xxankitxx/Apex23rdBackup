"""s14: the c20_9e near-miss at the TRADE level. Expiry-day pairs c20_9y / c20_9e on the same trigger and contract:
is (9e - 9y) different when er_day >= 0.08, beyond what the day itself explains? Within-day permutation of the flag.
Also the same split for the other quick exits (c20_9t, c20_9h, fx_c20_9y), to see whether the split is a property of
the trades (then every quick exit should show it) or of one sibling (then it is more likely chance)."""
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 250)
df = lab.trades()
y = df[(df.book == "c20_9y") & df.expiry_day].assign(trig_s=lambda x: x.trigger_t.round(0))
y["peak_pct"] = 100 * y.peak_pts / y.entry
print("c20_9y expiry trades by er_day at the trigger (the trade itself, no sibling):")
y["hi"] = y.w_er_day >= 0.08
print(y.groupby("hi").agg(n=("ret_pct", "size"), days=("day", "nunique"), winners=("ret_pct", lambda s: int((s > 0).sum())), sum_ret=("ret_pct", "sum"),
                          mean_ret=("ret_pct", "mean"), sum_peak=("peak_pct", "sum"), runners_25=("peak_pct", lambda s: int((s >= 25).sum())),
                          runners_40=("peak_pct", lambda s: int((s >= 40).sum())), med_peak=("peak_pct", "median")).round(2).to_string())
print(y.groupby(["day", "hi"]).agg(n=("ret_pct", "size"), sum_ret=("ret_pct", "sum"), sum_peak=("peak_pct", "sum"),
                                   runners_40=("peak_pct", lambda s: int((s >= 40).sum()))).round(1).to_string())
print()
rng = np.random.default_rng(5)
for q in ("c20_9e", "c20_9t", "c20_9h", "fx_c20_9y"):
    b = df[(df.book == q) & df.expiry_day].assign(trig_s=lambda x: x.trigger_t.round(0))
    m = y.merge(b[["day", "trig_s", "key", "ret_pct", "t_out"]], on=["day", "trig_s", "key"], suffixes=("", "_q"))
    m["d"] = m.ret_pct_q - m.ret_pct                     # > 0: the quick exit did better on this trade
    m = m[m.w_er_day.notna()]
    g = m.groupby("hi").agg(pairs=("d", "size"), quick_better=("d", lambda s: int((s > 0).sum())), quick_worse=("d", lambda s: int((s < 0).sum())),
                            sum_d=("d", "sum"), mean_d=("d", "mean"), median_d=("d", "median"))
    obs = m.d[m.hi].mean() - m.d[~m.hi].mean()
    idx = [np.where(m.day.values == dd)[0] for dd in m.day.unique()]
    hi = m.hi.values.copy()
    dv = m.d.values
    hits = 0
    NP = 5000
    for _ in range(NP):
        sh = hi.copy()
        for ix in idx:
            sh[ix] = hi[rng.permutation(ix)]
        if sh.sum() in (0, len(sh)):
            continue
        hits += (dv[sh].mean() - dv[~sh].mean()) >= obs - 1e-12
    print(f"== {q}: {len(m)} expiry pairs on {m.day.nunique()} days; mean(quick - 9y) when er_day >= 0.08 minus when < 0.08 = {obs:+.2f} % a trade; "
          f"within-day permutation p (one-sided) = {hits / NP:.3f}")
    print(g.round(2).to_string())
    print(m.groupby(["day", "hi"]).agg(pairs=("d", "size"), sum_d=("d", "sum")).round(1).T.to_string())
    print()
