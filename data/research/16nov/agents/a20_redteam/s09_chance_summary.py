"""s09: the chance bar for a veto. The whole single-item search (13,273 conditions on 392 items) on the real data
(s07 / s08 real) against the same search on re-dealt photographs (s08 shuffle, s08 shift)."""
import glob
import numpy as np
import pandas as pd

pd.set_option("display.width", 250)
real = pd.read_csv("null_real.csv").iloc[0]
T = pd.read_parquet("scan_real.parquet")


def show(mode):
    N = pd.read_csv(f"null_{mode}.csv")
    N = N[N["mode"] == mode].drop_duplicates(["seed", "it"])
    print(f"\n=== re-dealt photographs, mode {mode}: {len(N)} re-deals of the whole search ===")
    for k, lab_ in (("max", "best veto's account improvement (points over 13 days)"), ("q99", "99th percentile of the account improvement over all conditions"),
                    ("share_improve", "share of conditions that improve the account"),
                    ("n_pre", "conditions passing the bar without the shuffle clause"), ("n_bar", "conditions passing EVERY clause of the brief's veto bar"),
                    ("n_bar_items", "different items with a condition passing every clause"), ("max_bar", "best account improvement among those passing every clause"),
                    ("n_strict", "passing every clause AND better on 2+ more days than worse AND positive without the best day"),
                    ("min_p_top40", "smallest shuffle p in the search"), ("max_better_minus_worse", "largest (days better - days worse)")):
        v = N[k].dropna()
        r = real[k]
        if k == "min_p_top40":
            pv = float((v <= r + 1e-12).mean())
        else:
            pv = float((v >= r - 1e-9).mean()) if len(v) else np.nan
        print(f"  {lab_:95s} real {r:9.3f} | chance: median {v.median():9.3f}  5%-95% [{v.quantile(.05):8.3f}, {v.quantile(.95):8.3f}]  max {v.max():8.3f} | share of re-deals at least as good as real {pv:.3f}")
    print(f"  re-deals with at least ONE condition passing every clause: {float((N.n_bar > 0).mean()):.3f};  with 10+: {float((N.n_bar >= 10).mean()):.3f};"
          f"  with one passing the strict form: {float((N.n_strict > 0).mean()):.3f}")
    D = np.vstack([np.load(f)["draws"] for f in glob.glob(f"null_{mode}_draws_*.npz")])
    sd, p, better, worse, isbar, k, bsum, wo = D.T
    print(f"  single random vetoes under chance: {len(sd)} draws (a random item, then a random threshold)")
    print("    account improvement quantiles:", {q: round(float(np.quantile(sd, q)), 1) for q in (.5, .9, .95, .99, .999)}, " share > 0:", round(float((sd > 0).mean()), 3),
          " share passing the whole bar:", round(float(isbar.mean()), 4))
    q99 = np.quantile(sd, .99)
    top = sd >= q99
    print(f"    best 1 % by account improvement (>= {q99:+.1f}): median improvement {np.median(sd[top]):+.1f}; shuffle p median {np.median(p[top]):.4f}, share with p <= 0.05 {float((p[top] <= .05).mean()):.3f}; "
          f"days better median {np.median(better[top]):.0f}, worse median {np.median(worse[top]):.0f}; share passing the whole bar {float(isbar[top].mean()):.3f}")
    print(f"    shuffle p under chance: share <= 0.05 {float((p <= .05).mean()):.4f}, <= 0.01 {float((p <= .01).mean()):.4f}  (a fair test gives 0.05 and 0.01)")
    rng = np.random.default_rng(3)
    for n in (20, 50, 100, 200, 500, 1000):
        ix = rng.integers(0, len(sd), (4000, n))
        b = sd[ix].max(1); bp = p[ix].min(1); anyb = isbar[ix].max(1)
        print(f"    an agent who tries {n:4d} random vetoes: best account improvement median {np.median(b):+7.1f}, 95th pct {np.quantile(b, .95):+7.1f}; smallest shuffle p median {np.median(bp):.4f}; "
              f"finds at least one that passes every clause with probability {float(anyb.mean()):.3f}")
    return N


Ns = show("shuffle")
try:
    Nh = show("shift")
except Exception as e:  # noqa: BLE001
    print("no shift results yet", e)
print("\nreal data, for reference: conditions passing every clause", int(T.bar.sum()), "on", T[T.bar].col.nunique(), "items; best", T.acc_sum_diff.max())
