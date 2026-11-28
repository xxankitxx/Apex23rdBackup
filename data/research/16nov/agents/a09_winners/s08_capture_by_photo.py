"""s08: does what a c20_9y trade keeps of its peak depend on something known at the trigger?
For each charter item: trades, days, winners, sum of peaks, sum of results, share kept, runners (peak >= 25 %), and on
the matched c20_9y / c20_9t pairs the sum of (9y - 9t). Then a within-day permutation test of 'runner' against each
item (is the runner share different between the buckets beyond what the day itself explains?)."""
import random
import sys
sys.path.insert(0, r"D:\ApexOptions\data\research\16nov")
import lab
import numpy as np
import pandas as pd

pd.set_option("display.width", 280)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_rows", 400)

df = lab.trades()
y = df[df.book == "c20_9y"].copy()
y["peak_pct"] = 100 * y.peak_pts / y.entry
y["runner"] = y.peak_pct >= 25
t = df[df.book == "c20_9t"].copy()
y["trig_s"] = y.trigger_t.round(0)
t["trig_s"] = t.trigger_t.round(0)
pair = y.merge(t[["day", "trig_s", "key", "ret_pct", "t_out"]], on=["day", "trig_s", "key"], how="left", suffixes=("", "_t"))
pair["d_yt"] = pair.ret_pct - pair.ret_pct_t           # NaN when the rent-trail book had no trade on that trigger
y = pair

B = {
    "expiry_day": lambda r: "expiry" if r.w_expiry_day else "normal",
    "dte": lambda r: "0" if r.w_dte == 0 else ("1-2" if r.w_dte <= 2 else "3+"),
    "er_day": lambda r: None if pd.isna(r.w_er_day) else ("<0.05" if r.w_er_day < 0.05 else ("0.05-0.12" if r.w_er_day < 0.12 else ">=0.12")),
    "regime": lambda r: r.w_regime,
    "regime_with": lambda r: str(bool(r.w_regime_with)),
    "hmm_state": lambda r: str(int(r.w_hmm_state)),
    "mins_open": lambda r: "<60" if r.w_mins_open < 60 else ("60-120" if r.w_mins_open < 120 else ("120-240" if r.w_mins_open < 240 else ">=240")),
    "strad_state": lambda r: r.w_strad_state,
    "vix": lambda r: "<16.6" if r.w_vix < 16.6 else ">=16.6",
    "range_vs_strad": lambda r: "<1" if r.w_range_vs_strad < 1 else ">=1",
    "rv_ratio": lambda r: "<1" if r.w_rv_ratio < 1 else ">=1",
    "theta_be15": lambda r: "<9" if r.w_theta_be15 < 9 else ">=9",
}
print("c20_9y: %d trades on %d days; winners %d; sum of results %+.1f %%; sum of peaks %.1f %%; runners (peak >= 25 %%) %d"
      % (len(y), y.day.nunique(), (y.ret_pct > 0).sum(), y.ret_pct.sum(), y.peak_pct.sum(), y.runner.sum()))
perm_rows = []
for name, fn in B.items():
    y["_b"] = y.apply(fn, axis=1)
    g = y.dropna(subset=["_b"]).groupby("_b").agg(
        n=("ret_pct", "size"), days=("day", "nunique"), winners=("ret_pct", lambda s: int((s > 0).sum())),
        sum_ret=("ret_pct", "sum"), sum_peak=("peak_pct", "sum"), mean_ret=("ret_pct", "mean"),
        runners=("runner", "sum"), pairs=("d_yt", "count"), sum_9y_minus_9t=("d_yt", "sum"))
    g["kept"] = g.sum_ret / g.sum_peak
    g["runner_share"] = g.runners / g.n
    print()
    print("--", name, "(evaluable on %d of %d trades)" % (y._b.notna().sum(), len(y)))
    print(g.round(2).to_string())
    # within-day permutation: is the spread of the runner share across buckets larger than chance?
    yy = y.dropna(subset=["_b"])
    if yy._b.nunique() < 2:
        continue

    codes, _u = pd.factorize(yy._b.values)
    nb = len(_u)
    run_v = yy.runner.values.astype(float)
    ret_v = yy.ret_pct.values.astype(float)

    def stat(c, v):
        cnt = np.bincount(c, minlength=nb)
        m = np.bincount(c, weights=v, minlength=nb) / np.maximum(cnt, 1)
        m = m[cnt > 0]
        return float(m.max() - m.min())
    obs, obs2 = stat(codes, run_v), stat(codes, ret_v)
    rng = np.random.default_rng(11)
    idx_by_day = [np.where(yy.day.values == d)[0] for d in yy.day.unique()]
    hits = hits2 = 0
    NP = 2000
    for _ in range(NP):
        sh = codes.copy()
        for ix in idx_by_day:
            sh[ix] = codes[rng.permutation(ix)]
        hits += stat(sh, run_v) >= obs - 1e-12
        hits2 += stat(sh, ret_v) >= obs2 - 1e-12
    perm_rows.append(dict(item=name, buckets=int(yy._b.nunique()), spread_runner_share=round(obs, 3), p_within_day=round(hits / NP, 3),
                          spread_mean_ret=round(obs2, 2), p_mean_ret_within_day=round(hits2 / NP, 3)))
print()
print("== within-day permutation (labels shuffled inside each day, 2,000 times): is the bucket spread more than chance?")
print(pd.DataFrame(perm_rows).to_string(index=False))
print("items tested:", len(perm_rows))
